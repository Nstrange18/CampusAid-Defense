import { ContentSkeleton } from '../components/Loading';
import { SupportDelivery } from './SupportDelivery';
import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { api } from '../api';
import { Clock, CheckCircle, XCircle, FileText, ArrowLeft, AlertCircle, HelpCircle, ShieldCheck, HeartHandshake } from 'lucide-react';

export const RequestStatus = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [request, setRequest] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchRequest = async () => {
      try {
        const data = await api.get(`/students/requests/${id}`);
        setRequest(data);
      } catch (err) {
        setError(err.message || "Failed to load request details");
      } finally {
        setLoading(false);
      }
    };
    fetchRequest();
  }, [id]);

  if (loading) {
    return (
      <ContentSkeleton variant="form" message="Loading status details" />
    );
  }

  if (error || !request) {
    return (
      <div className="bg-red-50 dark:bg-red-950/20 p-6 rounded-2xl border border-red-200 dark:border-red-900/40 text-center space-y-4 max-w-md mx-auto transition-colors duration-300">
        <AlertCircle className="h-10 w-10 text-red-500 mx-auto" />
        <h4 className="font-bold text-red-800 dark:text-red-400">Error Loading Status</h4>
        <p className="text-xs text-red-700 dark:text-slate-300">{error || "Record not found"}</p>
        <button onClick={() => navigate('/student/dashboard')} className="px-4 py-2 bg-red-600 text-white rounded-lg text-xs font-bold">
          Back to Dashboard
        </button>
      </div>
    );
  }

  const getStatusBanner = () => {
    const lifecycleStatus = request.application_status === 'approved' ? request.campaign_status : request.application_status;
    switch (lifecycleStatus) {
      case 'awaiting_institutional_verification':
        return <div role="status" className="p-5 border rounded-2xl bg-amber-50 dark:bg-amber-950/20 text-amber-900 dark:text-amber-200"><h4 className="font-bold">Awaiting Institutional Verification</h4><p className="mt-2">Your request is saved for private review, not yet verified or approved. An authorized Administrator must record the missing student/support verification. You may also add appropriate private evidence from your dashboard.</p></div>;
      case 'submitted':
      case 'under_review':
        return (
          <div className="p-5 bg-amber-50 dark:bg-amber-900/20 border border-amber-300 dark:border-amber-900/30 rounded-2xl flex gap-3 text-amber-800 dark:text-amber-400 shadow-sm transition-colors duration-300">
            <Clock className="h-6 w-6 text-amber-600 dark:text-amber-500 shrink-0 mt-0.5 animate-pulse" />
            <div className="space-y-1">
              <h4 className="font-bold text-sm">Application Under Review</h4>
              <p className="text-xs text-amber-700 dark:text-amber-300 leading-relaxed">
                Authorized campus administrators are reviewing your disability-support evidence. Your private evidence is not shown to donors.
              </p>
            </div>
          </div>
        );
      case 'active':
        return (
          <div className="p-5 bg-emerald-50 dark:bg-emerald-950/20 border border-emerald-300 dark:border-emerald-900/30 rounded-2xl flex gap-3 text-emerald-800 dark:text-emerald-450 shadow-sm transition-colors duration-300">
            <CheckCircle className="h-6 w-6 text-emerald-600 dark:text-emerald-500 shrink-0 mt-0.5" />
            <div className="space-y-2">
              <h4 className="font-bold text-sm">Application Approved & Published!</h4>
              <p className="text-xs text-emerald-700 dark:text-emerald-300 leading-relaxed">
                Your request is now live as a donation campaign! Donors can view and support your campaign.
              </p>
              {request.admin_decision_reason && (
                <div className="p-3 bg-white/60 dark:bg-slate-950/40 rounded-xl border border-emerald-200/50 dark:border-emerald-900/30 text-[11px] text-emerald-800 dark:text-emerald-400">
                  <span className="font-bold">Admin Review Notes:</span> {request.admin_decision_reason}
                </div>
              )}
            </div>
          </div>
        );
      case 'rejected':
        return (
          <div className="p-5 bg-red-50 dark:bg-red-950/20 border border-red-200 dark:border-red-900/40 rounded-2xl flex gap-3 text-red-800 dark:text-red-400 shadow-sm transition-colors duration-300">
            <XCircle className="h-6 w-6 text-red-500 shrink-0 mt-0.5" />
            <div className="space-y-2">
              <h4 className="font-bold text-sm">Application Declined</h4>
              <p className="text-xs text-red-700 dark:text-red-300 leading-relaxed">
                Unfortunately, your application was not approved by the administrator.
              </p>
              {request.admin_decision_reason && (
                <div className="p-3 bg-white/60 dark:bg-slate-950/40 rounded-xl border border-red-200 dark:border-red-900/30 text-[11px] text-red-800 dark:text-red-400 font-medium">
                  <span className="font-bold">Reason:</span> {request.admin_decision_reason}
                </div>
              )}
            </div>
          </div>
        );
      case 'funded':
      case 'closed':
        return (
          <div className="p-5 bg-blue-50 dark:bg-blue-950/20 border border-blue-200 dark:border-blue-800 rounded-2xl flex gap-3 text-blue-800 dark:text-blue-400 shadow-sm transition-colors duration-300">
            <HeartHandshake className="h-6 w-6 text-blue-600 dark:text-blue-500 shrink-0 mt-0.5" />
            <div className="space-y-2">
              <h4 className="font-bold text-sm">{lifecycleStatus === 'closed' ? 'Fundraising Financially Closed — Delivery Tracked Separately' : 'Campaign Fully Funded!'}</h4>
              <p className="text-xs text-blue-700 dark:text-blue-300 leading-relaxed">
                The target of ₦{request.amount_needed.toLocaleString()} has been met. External payment and support delivery are tracked separately from fundraising.
              </p>
            </div>
          </div>
        );
      default:
        return null;
    }
  };

  const checklistItems = [
    { label: "Student identity confirmed", status: request.checklist?.student_identity_confirmed },
    { label: "Matric number confirmed", status: request.checklist?.matric_number_confirmed },
    { label: "Faculty/Department confirmed", status: request.checklist?.department_faculty_confirmed },
    { label: "Uploaded documents reviewed", status: request.checklist?.documents_reviewed },
    { label: "Disability evidence pathway confirmed", status: request.checklist?.disability_evidence_confirmed },
    { label: "Disability-related support need confirmed", status: request.checklist?.support_need_confirmed },
    { label: "Requested amount is reasonable", status: request.checklist?.requested_amount_reasonable },
    { label: "Duplicate support checked", status: request.checklist?.duplicate_support_checked }
  ];

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center gap-3">
        <button
          aria-label="Back to student dashboard"
          onClick={() => navigate('/student/dashboard')}
          className="p-2 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-xl transition-all border border-slate-200 dark:border-slate-800"
        >
          <ArrowLeft className="h-4 w-4 text-slate-600 dark:text-slate-350" />
        </button>
        <div>
          <h3 className="text-lg font-bold text-slate-800 dark:text-slate-100">Support Request Status</h3>
          <p className="text-xs text-slate-500 dark:text-slate-400">Track the verification checks and live fundraising metrics</p>
        </div>
      </div>

      {getStatusBanner()}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Campaign Metrics Summary */}
        <div className="bg-white dark:bg-slate-900 p-6 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm space-y-5 transition-colors duration-300">
          <h4 className="font-bold text-slate-800 dark:text-slate-100 text-sm border-b border-slate-100 dark:border-slate-800 pb-3">Fundraising Status</h4>
          
          <div className="space-y-4">
            <div className="flex items-center justify-between text-xs">
              <span className="text-slate-500 dark:text-slate-400">Fundraising Target:</span>
              <span className="font-bold text-slate-800 dark:text-slate-100">₦{request.amount_needed.toLocaleString()}</span>
            </div>
            
            <div className="flex items-center justify-between text-xs">
              <span className="text-slate-500 dark:text-slate-400">Amount Raised:</span>
              <span className="font-bold text-blue-600 dark:text-blue-400">₦{request.amount_raised.toLocaleString()}</span>
            </div>

            <div className="space-y-1.5 pt-2">
              <div className="w-full bg-slate-100 dark:bg-slate-950/40 rounded-full h-2 border border-slate-200 dark:border-slate-850 overflow-hidden">
                <div 
                  className="bg-blue-600 h-full rounded-full transition-all duration-500" 
                  style={{ width: `${Math.min(100, (request.amount_raised / request.amount_needed) * 100)}%` }}
                />
              </div>
              <div className="flex justify-between text-[10px] text-slate-400 dark:text-slate-500 font-bold">
                <span>{Math.min(100, Math.round((request.amount_raised / request.amount_needed) * 100))}% Funded</span>
                <span>₦{(request.amount_needed - request.amount_raised).toLocaleString()} left</span>
              </div>
            </div>
          </div>

          <div className="h-[1px] bg-slate-100 dark:bg-slate-800" />

          <div className="space-y-3">
            <h5 className="text-xs font-bold text-slate-600 dark:text-slate-450 uppercase tracking-wider">Institution-Managed Payment Policy</h5>
            {request.student_bank_name ? (
              <div className="p-3 bg-slate-50 dark:bg-slate-900/20 border border-slate-200 dark:border-slate-800 rounded-xl space-y-1.5 text-xs text-slate-600 dark:text-slate-350">
                <p>Historical student account details only; not eligible for new campaign payments.</p>
                <p><span className="font-semibold dark:text-slate-400">Bank:</span> {request.student_bank_name}</p>
                <p><span className="font-semibold dark:text-slate-400">Account Name:</span> {request.student_account_name}</p>
                <p><span className="font-semibold dark:text-slate-400">Account Number:</span> {request.student_account_number}</p>
              </div>
            ) : (
              <div className="p-3 bg-slate-50 dark:bg-slate-900/20 border border-slate-200 dark:border-slate-800 rounded-xl text-xs text-slate-500 dark:text-slate-400 italic">
                The institution manages external payments to approved departments or providers for this support request. Students do not receive campaign proceeds directly.
              </div>
            )}
          </div>
        </div>

        <SupportDelivery request={request} />
        {/* Verification Checklist Details */}
        <div className="bg-white dark:bg-slate-900 p-6 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm lg:col-span-2 space-y-5 transition-colors duration-300">
          <div className="flex items-center gap-2 border-b border-slate-100 dark:border-slate-800 pb-3">
            <ShieldCheck className="h-5 w-5 text-blue-600 dark:text-blue-450" />
            <h4 className="font-bold text-slate-800 dark:text-slate-100 text-sm">Administrator Verification Checklist</h4>
          </div>

          {!request.checklist ? (
            <div className="text-center py-10 text-slate-400 dark:text-slate-500">
              <HelpCircle className="h-8 w-8 mx-auto mb-2 text-slate-300 dark:text-slate-600" />
              <p className="text-xs font-medium">Checklist review has not started yet.</p>
              <p className="text-[10px] text-slate-405 dark:text-slate-500 mt-0.5">The administrator will inspect your uploaded documents shortly.</p>
            </div>
          ) : (
            <div className="space-y-3">
              {checklistItems.map((item, index) => (
                <div key={index} className="flex items-center justify-between p-3 border border-slate-100 dark:border-slate-800 rounded-xl hover:bg-slate-50/40 dark:hover:bg-slate-800/30 transition-colors">
                  <span className="text-xs text-slate-600 dark:text-slate-350 font-semibold">{item.label}</span>
                  {item.status ? (
                    <span className="inline-flex items-center gap-1 text-[10px] font-bold text-emerald-705 bg-emerald-50 dark:bg-emerald-950/20 px-2.5 py-1 rounded-full border border-emerald-100 dark:border-emerald-900/30">
                      <CheckCircle className="h-3 w-3" />
                      Verified
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1 text-[10px] font-bold text-slate-400 bg-slate-50 dark:bg-slate-950/40 px-2.5 py-1 rounded-full border border-slate-100 dark:border-slate-800">
                      <Clock className="h-3 w-3" />
                      Awaiting Check
                    </span>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

      </div>
    </div>
  );
};
export default RequestStatus;
