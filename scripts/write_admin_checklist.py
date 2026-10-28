"""Rewrites frontend/src/pages/AdminChecklist.jsx with:
1. Complete elimination of Unicode escape rendering issues.
2. Fix for the 10/10 verification contradiction:
   - Validates whether selected pathways actually have matching uploaded private documents or documented institutional alternatives.
   - Clarifies the 3 dimensions: Checklist criteria completion, Evidence/Institutional verification status, and Overall approval readiness.
   - Guides the administrator to 'approved_alternative' when no disability documents exist.
3. Clean user-facing labels without raw database IDs.
"""
import pathlib

TARGET = pathlib.Path(__file__).parent.parent / "frontend" / "src" / "pages" / "AdminChecklist.jsx"

CONTENT = r"""import { ContentSkeleton } from '../components/Loading';
import React, { useState, useEffect, useMemo } from 'react';
import { Link, useParams, useNavigate } from 'react-router-dom';
import { api } from '../api';
import { useAuth } from '../context/AuthContext';
import {
  ShieldCheck, ArrowLeft, Send, CheckCircle, Clock,
  AlertTriangle, AlertCircle, UserCheck, HeartHandshake,
  Receipt, Building2, Info, ChevronRight, Lock, FileText, FileX
} from 'lucide-react';

/* ── Document Type Mappings ──────────────────────────────────── */

const STUDENT_DOCUMENT_TYPES = {
  student_id_card: 'Student ID Card',
  matriculation_evidence: 'Matriculation Document',
  admission_registration: 'Admission / Registration Record',
};

const SUPPORT_DOCUMENT_MAPPING = {
  medical_professional: 'medical_professional_report',
  government_certificate: 'government_disability_certificate',
  university_support_office: 'university_support_office',
  accessibility_assessment: 'accessibility_assessment',
};

const SUPPORT_DOCUMENT_LABELS = {
  university_support_office: 'University Disability / Support Office Confirmation',
  medical_professional: 'Medical or Rehabilitation Professional Report',
  government_certificate: 'Government Disability Certificate',
  accessibility_assessment: 'Accessibility or Assistive-Needs Assessment',
};

/* ── Sub-components ──────────────────────────────────────────── */

function CheckItem({ id, label, description, checked, onChange }) {
  return (
    <label
      htmlFor={id}
      className={`flex items-start gap-3 p-3 rounded-xl border cursor-pointer transition-all duration-200 ${
        checked
          ? 'bg-blue-50 dark:bg-blue-900/10 border-blue-300 dark:border-blue-800'
          : 'bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 hover:border-slate-300 dark:hover:border-slate-700'
      }`}
    >
      <input
        id={id}
        type="checkbox"
        checked={checked}
        onChange={e => onChange(e.target.checked)}
        className="mt-0.5 h-4 w-4 shrink-0 rounded border-slate-300 dark:border-slate-600 text-blue-600 focus:ring-blue-500/30 cursor-pointer"
      />
      <div className="min-w-0">
        <p className="text-xs font-semibold text-slate-800 dark:text-slate-100 leading-snug">{label}</p>
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5 leading-relaxed">{description}</p>
      </div>
      {checked && <CheckCircle className="h-4 w-4 text-blue-500 shrink-0 mt-0.5 ml-auto" />}
    </label>
  );
}

function GroupCard({ icon: Icon, title, subtitle, headerClass, completed, total, children }) {
  const pct = total > 0 ? Math.round((completed / total) * 100) : 0;
  return (
    <div className="bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm overflow-hidden">
      <div className={`px-4 py-3 flex items-center gap-2.5 border-b border-slate-100 dark:border-slate-800 ${headerClass}`}>
        <Icon className="h-4 w-4 shrink-0" />
        <div className="min-w-0 flex-1">
          <p className="text-xs font-bold">{title}</p>
          {subtitle && <p className="text-xs opacity-70 truncate">{subtitle}</p>}
        </div>
        <span className="text-xs font-bold tabular-nums shrink-0">{completed}/{total}</span>
      </div>
      <div className="h-1 bg-slate-100 dark:bg-slate-800">
        <div
          className={`h-full transition-all duration-500 ${pct === 100 ? 'bg-blue-500' : 'bg-amber-400'}`}
          style={{ width: `${pct}%` }}
        />
      </div>
      <div className="p-3 space-y-2">{children}</div>
    </div>
  );
}

function SelectField({ id, label, value, onChange, options, required }) {
  return (
    <div className="space-y-1">
      <label htmlFor={id} className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
        {label}{required && <span className="text-red-500 ml-0.5">*</span>}
      </label>
      <select
        id={id}
        value={value}
        onChange={e => onChange(e.target.value)}
        className="w-full px-3 py-2 text-xs rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-800 dark:text-slate-100 focus:ring-2 focus:ring-blue-500/30 focus:border-blue-500 outline-none transition-all"
      >
        {options.map(({ value: v, label: l }) => (
          <option key={v} value={v}>{l}</option>
        ))}
      </select>
    </div>
  );
}

function ReferenceField({ id, label, value, onChange, required, hint }) {
  return (
    <div className="space-y-1">
      <label htmlFor={id} className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
        {label}{required && <span className="text-red-500 ml-0.5">*</span>}
      </label>
      {hint && <p className="text-xs text-slate-500 dark:text-slate-400">{hint}</p>}
      <textarea
        id={id}
        value={value}
        onChange={e => onChange(e.target.value)}
        minLength={20}
        maxLength={500}
        rows={3}
        placeholder="Minimum 20 characters — record the institutional source, reference ID, and check performed (do not include medical details)."
        className="w-full px-3 py-2 text-xs rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-slate-800 dark:text-slate-100 focus:ring-2 focus:ring-blue-500/30 focus:border-blue-500 outline-none transition-all resize-none"
      />
      <div className="flex justify-between items-center text-[10px]">
        <span className={value.trim().length >= 20 ? 'text-emerald-600 dark:text-emerald-400' : 'text-amber-600 dark:text-amber-400 font-semibold'}>
          {value.trim().length < 20 ? `${20 - value.trim().length} more characters required` : 'Reference length requirement met'}
        </span>
        <span className="text-slate-400">{value.length}/500</span>
      </div>
    </div>
  );
}

/* ── Approval Gate Validator ─────────────────────────────────── */

function computeApprovalGate({
  studentIdentity, matricNumber, deptFaculty, docsReviewed,
  disabilityEvidence, supportNeed, studentPathway, evidencePathway,
  studentReference, alternativeReference, amountReasonable, duplicateChecked,
  uploadedDocTypes, isTuition, reason
}) {
  const missing = [];

  // 1. Audit Checkbox items
  if (!studentIdentity)    missing.push('Student identity confirmed');
  if (!matricNumber)       missing.push('Matric number confirmed');
  if (!deptFaculty)        missing.push('Faculty / department confirmed');
  if (!docsReviewed)       missing.push('Verification evidence / institutional checks reviewed');
  if (!disabilityEvidence) missing.push('Disability-support evidence confirmed');
  if (!supportNeed)        missing.push('Disability-related support need confirmed');
  if (!amountReasonable)   missing.push('Requested amount is reasonable');
  if (!duplicateChecked)   missing.push('Previous assistance reviewed');

  // 2. Student Status Evidence Pathway
  if (!studentPathway) {
    missing.push('Student-status pathway selected');
  } else if (studentPathway === 'previously_verified') {
    if (studentReference.trim().length < 20) {
      missing.push('Student institutional reference (minimum 20 characters documenting check)');
    }
  } else {
    // Document pathway: must have uploaded document
    if (!uploadedDocTypes.includes(studentPathway)) {
      const docLabel = STUDENT_DOCUMENT_TYPES[studentPathway] || studentPathway;
      missing.push(`Student status: No uploaded ${docLabel} on file (choose 'Institutional record' if verifying via university records)`);
    }
  }

  // 3. Disability Support Evidence Pathway
  if (!evidencePathway) {
    missing.push('Disability-support pathway selected');
  } else if (evidencePathway === 'approved_alternative') {
    if (alternativeReference.trim().length < 20) {
      missing.push('Disability-support institutional reference (minimum 20 characters documenting check)');
    }
  } else {
    // Document pathway: must have matching uploaded document
    const requiredDocType = SUPPORT_DOCUMENT_MAPPING[evidencePathway];
    if (!uploadedDocTypes.includes(requiredDocType)) {
      const docLabel = SUPPORT_DOCUMENT_LABELS[evidencePathway] || evidencePathway;
      missing.push(`Disability support: No uploaded ${docLabel} on file (choose 'Administrator-approved institutional alternative' for institutional verification)`);
    }
  }

  // 4. Tuition-specific justification
  if (isTuition && reason.trim().length < 20) {
    missing.push('Tuition assistance decision comment (minimum 20 characters explaining disability-related connection)');
  }

  return missing;
}

/* ── Main Component ──────────────────────────────────────────── */

export const AdminChecklist = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const isPlatformAdmin = Boolean(user?.is_super_admin);

  const [request, setRequest]                         = useState(null);
  const [priorAssistance, setPriorAssistance]         = useState([]);
  const [reviewRequiredIds, setReviewRequiredIds]     = useState([]);
  const [duplicateReviewNote, setDuplicateReviewNote] = useState('');
  const [checklistExists, setChecklistExists]         = useState(false);
  const [loading, setLoading]                         = useState(true);

  const [studentIdentity, setStudentIdentity]         = useState(false);
  const [matricNumber, setMatricNumber]               = useState(false);
  const [deptFaculty, setDeptFaculty]                 = useState(false);
  const [docsReviewed, setDocsReviewed]               = useState(false);
  const [disabilityEvidence, setDisabilityEvidence]   = useState(false);
  const [supportNeed, setSupportNeed]                 = useState(false);
  const [evidencePathway, setEvidencePathway]         = useState('');
  const [studentPathway, setStudentPathway]           = useState('');
  const [studentReference, setStudentReference]       = useState('');
  const [alternativeReference, setAlternativeReference] = useState('');
  const [amountReasonable, setAmountReasonable]       = useState(false);
  const [duplicateChecked, setDuplicateChecked]       = useState(false);

  const [decision, setDecision] = useState('approve');
  const [reason, setReason]     = useState('');
  const [saving, setSaving]     = useState(false);
  const [error, setError]       = useState('');
  const [success, setSuccess]   = useState('');

  useEffect(() => {
    const loadData = async () => {
      try {
        const reqData = await api.get(`/admin/requests/${id}`);
        setRequest(reqData);
        const history = await api.get(
          `/admin/records/coordination/${reqData.student_id}?exclude_request_id=${id}`
        );
        setPriorAssistance(history.requests);
        setReviewRequiredIds(history.review_required_ids || []);
        try {
          const cl = await api.get(`/admin/requests/${id}/verification-checklist`);
          setStudentIdentity(cl.student_identity_confirmed);
          setMatricNumber(cl.matric_number_confirmed);
          setDeptFaculty(cl.department_faculty_confirmed);
          setDocsReviewed(cl.documents_reviewed);
          setDisabilityEvidence(cl.disability_evidence_confirmed);
          setSupportNeed(cl.support_need_confirmed);
          setEvidencePathway(cl.evidence_pathway || '');
          setStudentPathway(cl.student_status_pathway || '');
          setStudentReference(cl.student_status_reference || '');
          setAlternativeReference(cl.alternative_reference || '');
          setAmountReasonable(cl.requested_amount_reasonable);
          setDuplicateChecked(cl.duplicate_support_checked);
          setChecklistExists(true);
        } catch {
          setChecklistExists(false);
        }
      } catch (err) {
        setError(err.message || 'Failed to load checklist resources');
      } finally {
        setLoading(false);
      }
    };
    loadData();
  }, [id]);

  // Uploaded document types
  const uploadedDocTypes = useMemo(() => {
    return (request?.documents || [])
      .filter(d => d.private_access_available || d.document_type)
      .map(d => d.document_type);
  }, [request]);

  const isTuition = Boolean(request?.purpose && request.purpose.toLowerCase().includes('tuition'));

  // Approval gate checks
  const missingApprovalChecks = useMemo(() =>
    computeApprovalGate({
      studentIdentity, matricNumber, deptFaculty, docsReviewed,
      disabilityEvidence, supportNeed, studentPathway, evidencePathway,
      studentReference, alternativeReference, amountReasonable, duplicateChecked,
      uploadedDocTypes, isTuition, reason
    }),
    [studentIdentity, matricNumber, deptFaculty, docsReviewed,
     disabilityEvidence, supportNeed, studentPathway, evidencePathway,
     studentReference, alternativeReference, amountReasonable, duplicateChecked,
     uploadedDocTypes, isTuition, reason]
  );

  // Group counts
  const auditChecklistItems = [
    studentIdentity, matricNumber, deptFaculty, docsReviewed,
    disabilityEvidence, supportNeed, amountReasonable, duplicateChecked
  ];
  const auditCriteriaCount = auditChecklistItems.filter(Boolean).length;
  const auditCriteriaTotal = 8;
  const auditCriteriaPct = Math.round((auditCriteriaCount / auditCriteriaTotal) * 100);

  // Evidence status checks
  const isStudentStatusValid = useMemo(() => {
    if (!studentPathway) return false;
    if (studentPathway === 'previously_verified') return studentReference.trim().length >= 20;
    return uploadedDocTypes.includes(studentPathway);
  }, [studentPathway, studentReference, uploadedDocTypes]);

  const isDisabilitySupportValid = useMemo(() => {
    if (!evidencePathway) return false;
    if (evidencePathway === 'approved_alternative') return alternativeReference.trim().length >= 20;
    const mapped = SUPPORT_DOCUMENT_MAPPING[evidencePathway];
    return uploadedDocTypes.includes(mapped);
  }, [evidencePathway, alternativeReference, uploadedDocTypes]);

  const isInstitutional = request?.application_status === 'awaiting_institutional_verification';
  const isApprovalReady = missingApprovalChecks.length === 0;

  // Selected pathway document presence checks
  const studentDocMissing = studentPathway && studentPathway !== 'previously_verified' && !uploadedDocTypes.includes(studentPathway);
  const supportDocMissing = evidencePathway && evidencePathway !== 'approved_alternative' && !uploadedDocTypes.includes(SUPPORT_DOCUMENT_MAPPING[evidencePathway]);

  const buildPayload = () => ({
    student_identity_confirmed:   studentIdentity,
    matric_number_confirmed:      matricNumber,
    department_faculty_confirmed: deptFaculty,
    documents_reviewed:           docsReviewed,
    financial_need_confirmed:     false,
    disability_evidence_confirmed: disabilityEvidence,
    support_need_confirmed:       supportNeed,
    evidence_pathway:             evidencePathway || null,
    student_status_pathway:       studentPathway || null,
    student_status_reference:     studentReference.trim() || null,
    alternative_reference:        alternativeReference.trim() || null,
    requested_amount_reasonable:  amountReasonable,
    duplicate_support_checked:    duplicateChecked,
    decision_recorded:            false,
  });

  const handleSubmit = async (e, saveOnly = false) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    if (!saveOnly && !reason.trim()) {
      setError('A decision comment is required before committing a decision.');
      return;
    }

    if (!saveOnly && decision === 'reject') {
      setSaving(true);
      try {
        await api.put(`/admin/requests/${id}/reject`, { reason: reason.trim() });
        setSuccess('Application declined. Decision recorded.');
        setTimeout(() => navigate('/admin/requests'), 2500);
      } catch (err) {
        setError(err.message || 'Unable to record rejection');
      } finally {
        setSaving(false);
      }
      return;
    }

    if (!saveOnly && decision === 'approve' && missingApprovalChecks.length > 0) {
      setError(`Cannot approve: ${missingApprovalChecks.length} verification requirement${missingApprovalChecks.length > 1 ? 's' : ''} not satisfied. See details below.`);
      return;
    }

    setSaving(true);
    try {
      const payload = buildPayload();
      if (checklistExists) {
        await api.put(`/admin/requests/${id}/verification-checklist`, payload);
      } else {
        await api.post(`/admin/requests/${id}/verification-checklist`, payload);
        setChecklistExists(true);
      }

      if (saveOnly) {
        setSuccess('Checklist progress saved. No approval or rejection has been recorded.');
        setSaving(false);
        return;
      }

      await api.put(`/admin/requests/${id}/approve`, {
        reason: reason.trim(),
        duplicate_review_note: duplicateReviewNote,
      });
      setSuccess('Application approved successfully. The campaign is now eligible for publication.');
      setTimeout(() => navigate('/admin/requests'), 2500);
    } catch (err) {
      if (err.status === 403 || err.message?.includes('Platform Administrator')) {
        setError('Authorization Required: Only a Platform Administrator can authorize or alter an institutional verification alternative.');
      } else {
        setError(err.message || 'Failed to save checklist or commit decision');
      }
      setSaving(false);
    }
  };

  if (loading) return <ContentSkeleton variant="form" message="Loading verification checklist" />;

  if (error && !request) {
    return (
      <div className="bg-red-50 dark:bg-red-950/20 p-6 rounded-2xl border border-red-200 dark:border-red-900/30 text-center space-y-4 max-w-md mx-auto">
        <AlertCircle className="h-10 w-10 text-red-500 mx-auto" />
        <h4 className="font-bold text-red-800 dark:text-red-400">Error</h4>
        <p className="text-xs text-red-700 dark:text-red-300">{error}</p>
        <button onClick={() => navigate('/admin/requests')}
          className="px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-lg text-xs font-bold cursor-pointer transition-colors">
          Back to List
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-5 pb-8">

      {/* Header */}
      <div className="flex items-center gap-3">
        <button
          aria-label="Back to application review"
          onClick={() => navigate(`/admin/requests/${id}/review`)}
          className="p-2 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-400 cursor-pointer transition-all"
        >
          <ArrowLeft className="h-4 w-4" />
        </button>
        <div className="min-w-0">
          <h3 className="text-base font-bold text-slate-800 dark:text-slate-100 truncate">Verification Checklist</h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 truncate">
            {request?.title} &mdash; <span className="font-semibold text-slate-700 dark:text-slate-300">{request?.student?.user?.full_name}</span>
          </p>
        </div>
      </div>

      {/* Banners */}
      {success && (
        <div role="status" className="flex items-center gap-2 p-4 bg-emerald-50 dark:bg-emerald-950/30 border border-emerald-300 dark:border-emerald-800 text-emerald-800 dark:text-emerald-300 text-xs font-semibold rounded-2xl">
          <CheckCircle className="h-4 w-4 shrink-0 text-emerald-500" />{success}
        </div>
      )}
      {error && (
        <div role="alert" className="flex items-start gap-2 p-4 bg-red-50 dark:bg-red-950/20 border border-red-200 dark:border-red-900/30 text-red-800 dark:text-red-300 text-xs font-semibold rounded-2xl">
          <AlertTriangle className="h-4 w-4 shrink-0 mt-0.5 text-red-500 animate-bounce" />
          <span>{error}</span>
        </div>
      )}

      {/* Institutional verification alert banner */}
      {isInstitutional && (
        <div className="flex items-start gap-3 p-4 bg-amber-50 dark:bg-amber-950/30 border border-amber-300 dark:border-amber-800 rounded-2xl">
          <Building2 className="h-5 w-5 text-amber-600 dark:text-amber-400 shrink-0 mt-0.5" />
          <div className="space-y-1">
            <p className="text-xs font-bold text-amber-800 dark:text-amber-300">Institutional Verification Requested by Student</p>
            <p className="text-xs text-amber-700 dark:text-amber-400 leading-relaxed">
              This student requested institutional verification because private evidence documents are unavailable.
              A <strong>Platform Administrator</strong> must independently verify student status and
              disability-support eligibility through university records, and record the source and reference using the
              <em> Previously verified</em> (student status) and <em> Administrator-approved alternative</em> (disability support) pathways.
            </p>
            <p className="text-xs text-amber-600 dark:text-amber-500 font-medium">
              Selecting a pathway is not itself verification &mdash; the institutional check must be performed and documented.
            </p>
          </div>
        </div>
      )}

      {/* ── THREE-DIMENSION VERIFICATION AUDIT SUMMARY ────────── */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">

        {/* Dimension 1: Audit Criteria Completion */}
        <div className="bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 p-4 space-y-2 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-slate-700 dark:text-slate-200">1. Audit Criteria</span>
            <span className={`text-xs font-bold tabular-nums ${auditCriteriaCount === auditCriteriaTotal ? 'text-emerald-600 dark:text-emerald-400' : 'text-amber-600 dark:text-amber-400'}`}>
              {auditCriteriaCount}/{auditCriteriaTotal} checked
            </span>
          </div>
          <div className="h-2 bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden">
            <div
              className={`h-full rounded-full transition-all duration-500 ${auditCriteriaCount === auditCriteriaTotal ? 'bg-emerald-500' : 'bg-amber-400'}`}
              style={{ width: `${auditCriteriaPct}%` }}
            />
          </div>
          <p className="text-[10px] text-slate-500 dark:text-slate-400">
            {auditCriteriaCount === auditCriteriaTotal ? 'All 8 required verification checkboxes confirmed' : `${auditCriteriaTotal - auditCriteriaCount} criteria pending confirmation`}
          </p>
        </div>

        {/* Dimension 2: Evidence & Institutional Verification */}
        <div className="bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 p-4 space-y-1.5 shadow-sm">
          <span className="text-xs font-bold text-slate-700 dark:text-slate-200">2. Evidence Verification</span>
          <div className="space-y-1 text-xs">
            <div className="flex items-center gap-1.5">
              {isStudentStatusValid ? (
                <CheckCircle className="h-3.5 w-3.5 text-emerald-500 shrink-0" />
              ) : (
                <Clock className="h-3.5 w-3.5 text-amber-500 shrink-0" />
              )}
              <span className={`truncate text-[11px] font-semibold ${isStudentStatusValid ? 'text-emerald-700 dark:text-emerald-400' : 'text-amber-700 dark:text-amber-400'}`}>
                Student: {studentPathway ? (studentPathway === 'previously_verified' ? 'Institutional Record' : (STUDENT_DOCUMENT_TYPES[studentPathway] || 'Uploaded Document')) : 'Not selected'}
              </span>
            </div>
            <div className="flex items-center gap-1.5">
              {isDisabilitySupportValid ? (
                <CheckCircle className="h-3.5 w-3.5 text-emerald-500 shrink-0" />
              ) : (
                <AlertTriangle className="h-3.5 w-3.5 text-red-500 shrink-0" />
              )}
              <span className={`truncate text-[11px] font-semibold ${isDisabilitySupportValid ? 'text-emerald-700 dark:text-emerald-400' : 'text-red-700 dark:text-red-400'}`}>
                Disability: {evidencePathway ? (evidencePathway === 'approved_alternative' ? 'Institutional Alternative' : (SUPPORT_DOCUMENT_LABELS[evidencePathway] || 'Uploaded Document')) : 'Not selected'}
              </span>
            </div>
          </div>
        </div>

        {/* Dimension 3: Overall Approval Readiness */}
        <div className={`rounded-2xl border p-4 space-y-1.5 shadow-sm ${isApprovalReady ? 'bg-emerald-50 dark:bg-emerald-950/20 border-emerald-300 dark:border-emerald-800' : 'bg-amber-50 dark:bg-amber-950/20 border-amber-300 dark:border-amber-800'}`}>
          <div className="flex items-center gap-1.5">
            {isApprovalReady ? (
              <CheckCircle className="h-4 w-4 text-emerald-600 dark:text-emerald-400 shrink-0" />
            ) : (
              <Lock className="h-4 w-4 text-amber-600 dark:text-amber-400 shrink-0" />
            )}
            <span className={`text-xs font-bold ${isApprovalReady ? 'text-emerald-800 dark:text-emerald-300' : 'text-amber-800 dark:text-amber-300'}`}>
              3. {isApprovalReady ? 'Ready for Approval' : 'Approval Blocked'}
            </span>
          </div>
          <p className="text-[10px] text-slate-600 dark:text-slate-400">
            {isApprovalReady
              ? 'All audit criteria, evidence pathways, and references satisfied.'
              : `${missingApprovalChecks.length} requirement${missingApprovalChecks.length > 1 ? 's' : ''} blocking approval.`}
          </p>
        </div>

      </div>

      {/* Pending Items Guidance Box */}
      {missingApprovalChecks.length > 0 && (
        <div className="bg-slate-50 dark:bg-slate-900/60 rounded-2xl border border-slate-200 dark:border-slate-800 p-4 space-y-2">
          <p className="text-xs font-bold text-slate-700 dark:text-slate-300 flex items-center gap-1.5">
            <Clock className="h-3.5 w-3.5 text-amber-500" />
            Requirements Remaining for Approval:
          </p>
          <ul className="grid grid-cols-1 md:grid-cols-2 gap-1.5">
            {missingApprovalChecks.map((item, idx) => (
              <li key={idx} className="flex items-start gap-1.5 text-xs text-slate-600 dark:text-slate-400">
                <span className="text-amber-500 font-bold shrink-0">&bull;</span>
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      <form noValidate onSubmit={handleSubmit} className="grid grid-cols-1 lg:grid-cols-3 gap-5">

        {/* Left column: checklist groups */}
        <div className="lg:col-span-2 space-y-4">

          {/* GROUP 1: Student Identity */}
          <GroupCard
            icon={UserCheck}
            title="Student Identity & Enrollment"
            subtitle="Verify registration standing and enrollment record"
            headerClass="bg-blue-50 dark:bg-blue-950/30 text-blue-800 dark:text-blue-300"
            completed={[studentIdentity, matricNumber, deptFaculty].filter(Boolean).length}
            total={3}
          >
            <CheckItem id="chk-identity" label="Student identity confirmed"
              description="Full name and profile match registration record."
              checked={studentIdentity} onChange={setStudentIdentity} />
            <CheckItem id="chk-matric" label="Matric number confirmed"
              description="Cross-checked matric number against university database format."
              checked={matricNumber} onChange={setMatricNumber} />
            <CheckItem id="chk-dept" label="Faculty / department confirmed"
              description="Course and level correspond to current registration standing."
              checked={deptFaculty} onChange={setDeptFaculty} />

            <div className="pt-2 space-y-3 border-t border-slate-100 dark:border-slate-800">
              <SelectField
                id="student-pathway"
                label="A. Student-status evidence pathway"
                required
                value={studentPathway}
                onChange={setStudentPathway}
                options={[
                  { value: '', label: '— Select pathway —' },
                  { value: 'student_id_card', label: `Private student ID card ${uploadedDocTypes.includes('student_id_card') ? '(file on record)' : '(no file on record)'}` },
                  { value: 'matriculation_evidence', label: `Private matriculation evidence ${uploadedDocTypes.includes('matriculation_evidence') ? '(file on record)' : '(no file on record)'}` },
                  { value: 'admission_registration', label: `Private admission/registration evidence ${uploadedDocTypes.includes('admission_registration') ? '(file on record)' : '(no file on record)'}` },
                  { value: 'previously_verified', label: 'Institutional record — Platform Administrator verification required' },
                ]}
              />

              {/* Warning if selected document pathway has no uploaded file */}
              {studentDocMissing && (
                <div className="flex items-start gap-2 p-3 bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800 rounded-xl text-amber-800 dark:text-amber-300 text-xs">
                  <FileX className="h-4 w-4 shrink-0 text-amber-600 mt-0.5" />
                  <div>
                    <p className="font-semibold">No uploaded {STUDENT_DOCUMENT_TYPES[studentPathway] || 'document'} on file</p>
                    <p className="mt-0.5 text-slate-600 dark:text-slate-400">
                      This application does not contain a private {STUDENT_DOCUMENT_TYPES[studentPathway] || 'document'}.
                      To verify via university records instead, select <em>Institutional record — Platform Administrator verification required</em>.
                    </p>
                  </div>
                </div>
              )}

              {studentPathway === 'previously_verified' && (
                <div className="rounded-xl border border-amber-200 dark:border-amber-800 bg-amber-50 dark:bg-amber-950/30 p-3 space-y-2">
                  <div className="flex items-center gap-1.5">
                    <Lock className="h-3.5 w-3.5 text-amber-600 dark:text-amber-400" />
                    <p className="text-xs font-bold text-amber-700 dark:text-amber-300">
                      Platform Administrator authorization required
                      {isPlatformAdmin ? ' (you hold this privilege)' : ' (requires super admin authorization)'}
                    </p>
                  </div>
                  <ReferenceField
                    id="student-reference"
                    label="Institutional student-status reference"
                    required
                    hint="Record the registrar reference ID, system/record checked, and check performed (do not include medical details)."
                    value={studentReference}
                    onChange={setStudentReference}
                  />
                </div>
              )}

              {studentPathway && studentPathway !== 'previously_verified' && !studentDocMissing && (
                <div className="flex items-center gap-1.5 p-2.5 bg-blue-50 dark:bg-blue-950/30 rounded-xl border border-blue-200 dark:border-blue-900">
                  <CheckCircle className="h-3.5 w-3.5 text-blue-600 shrink-0" />
                  <p className="text-xs text-blue-700 dark:text-blue-400">Matching private {STUDENT_DOCUMENT_TYPES[studentPathway]} is on file and reviewed.</p>
                </div>
              )}
            </div>
          </GroupCard>

          {/* GROUP 2: Disability Support Eligibility */}
          <GroupCard
            icon={HeartHandshake}
            title="Disability Support Eligibility"
            subtitle="Independently verify support need and evidence (no diagnoses or photographs required)"
            headerClass="bg-violet-50 dark:bg-violet-950/30 text-violet-800 dark:text-violet-300"
            completed={[docsReviewed, disabilityEvidence, supportNeed].filter(Boolean).length}
            total={3}
          >
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Student status and disability eligibility are separate checks.
              No disability photograph is required. Quotes alone are not evidence.
            </p>
            <CheckItem id="chk-docs" label="Verification evidence / institutional checks reviewed"
              description="Only the evidence needed for the selected pathway has been reviewed."
              checked={docsReviewed} onChange={setDocsReviewed} />
            <CheckItem id="chk-evidence" label="Disability-support evidence confirmed"
              description="At least one accepted evidence pathway has been verified; not every document type is required."
              checked={disabilityEvidence} onChange={setDisabilityEvidence} />
            <CheckItem id="chk-need" label="Disability-related support need confirmed"
              description="The requested support addresses the documented functional barrier."
              checked={supportNeed} onChange={setSupportNeed} />

            <div className="space-y-3 pt-2 border-t border-slate-100 dark:border-slate-800">
              <SelectField
                id="support-pathway"
                label="B. Disability-support evidence pathway"
                required
                value={evidencePathway}
                onChange={setEvidencePathway}
                options={[
                  { value: '', label: '— Select ONE pathway —' },
                  { value: 'university_support_office', label: `University disability/support office confirmation ${uploadedDocTypes.includes('university_support_office') ? '(file on record)' : '(no file on record)'}` },
                  { value: 'medical_professional', label: `Medical or rehabilitation professional report ${uploadedDocTypes.includes('medical_professional_report') ? '(file on record)' : '(no file on record)'}` },
                  { value: 'government_certificate', label: `Government disability certificate ${uploadedDocTypes.includes('government_disability_certificate') ? '(file on record)' : '(no file on record)'}` },
                  { value: 'accessibility_assessment', label: `Accessibility or assistive-needs assessment ${uploadedDocTypes.includes('accessibility_assessment') ? '(file on record)' : '(no file on record)'}` },
                  { value: 'approved_alternative', label: 'Administrator-approved institutional alternative — Platform Administrator required' },
                ]}
              />

              {/* Warning if selected document pathway has no uploaded file */}
              {supportDocMissing && (
                <div className="flex items-start gap-2 p-3 bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800 rounded-xl text-amber-800 dark:text-amber-300 text-xs">
                  <FileX className="h-4 w-4 shrink-0 text-amber-600 mt-0.5" />
                  <div>
                    <p className="font-semibold">No uploaded document on file for this pathway</p>
                    <p className="mt-0.5 text-slate-600 dark:text-slate-400">
                      This application has no uploaded <em>{SUPPORT_DOCUMENT_LABELS[evidencePathway]}</em>.
                      Because the student requested institutional verification, please select
                      <strong> Administrator-approved institutional alternative</strong> and document the institutional check below.
                    </p>
                  </div>
                </div>
              )}

              {evidencePathway === 'approved_alternative' && (
                <div className="rounded-xl border border-amber-200 dark:border-amber-800 bg-amber-50 dark:bg-amber-950/30 p-3 space-y-2">
                  <div className="flex items-center gap-1.5">
                    <Lock className="h-3.5 w-3.5 text-amber-600 dark:text-amber-400" />
                    <p className="text-xs font-bold text-amber-700 dark:text-amber-300">
                      Platform Administrator authorization required
                      {isPlatformAdmin ? ' (you hold this privilege)' : ' (requires super admin authorization)'}
                    </p>
                  </div>
                  <ReferenceField
                    id="alternative-reference"
                    label="Institutional disability-support reference"
                    required
                    hint="Record the university disability support office / clinic source, reference ID, and verification check performed (omit diagnoses)."
                    value={alternativeReference}
                    onChange={setAlternativeReference}
                  />
                </div>
              )}

              {evidencePathway && evidencePathway !== 'approved_alternative' && !supportDocMissing && (
                <div className="flex items-center gap-1.5 p-2.5 bg-violet-50 dark:bg-violet-950/30 rounded-xl border border-violet-200 dark:border-violet-900">
                  <CheckCircle className="h-3.5 w-3.5 text-violet-600 shrink-0" />
                  <p className="text-xs text-violet-700 dark:text-violet-400">Matching private {SUPPORT_DOCUMENT_LABELS[evidencePathway]} is on file and reviewed.</p>
                </div>
              )}
            </div>
          </GroupCard>

          {/* GROUP 3: Financial & Duplicate Review */}
          <GroupCard
            icon={Receipt}
            title="Financial & Duplicate Review"
            subtitle="Amount validity and prior assistance check"
            headerClass="bg-slate-50 dark:bg-slate-800/50 text-slate-700 dark:text-slate-300"
            completed={[amountReasonable, duplicateChecked].filter(Boolean).length}
            total={2}
          >
            <CheckItem id="chk-amount" label="Requested amount is reasonable"
              description="Target is minimal, accurate, and direct-to-purpose. For tuition assistance, record the disability-related connection in the decision reason."
              checked={amountReasonable} onChange={setAmountReasonable} />
            <CheckItem id="chk-duplicate" label="Previous assistance reviewed"
              description="Recorded assistance reviewed; open-request exclusion verified. Distinct or repeat support is not automatically rejected."
              checked={duplicateChecked} onChange={setDuplicateChecked} />

            {priorAssistance.length > 0 ? (
              <section aria-label="Prior assistance review" className="rounded-xl border border-slate-200 dark:border-slate-700 p-3 space-y-2">
                <p className="text-xs font-bold text-slate-700 dark:text-slate-300">Prior Applications</p>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  One open application per student. Closed/cancelled support does not automatically block a distinct later request.
                </p>
                <div className="space-y-2">
                  {priorAssistance.map(row => (
                    <div key={row.request_id} className="text-xs space-y-0.5 p-2.5 bg-slate-50 dark:bg-slate-800/50 rounded-lg">
                      <Link className="underline font-semibold text-blue-700 dark:text-blue-400 hover:text-blue-800 flex items-center gap-1"
                        to={`/admin/requests/${row.request_id}/review`}>
                        {row.title || `Request #${row.request_id}`}
                        <ChevronRight className="h-3 w-3" />
                      </Link>
                      <p className="text-slate-600 dark:text-slate-400">{row.purpose} &middot; {row.requested_support_type} &middot; {row.application_status}/{row.campaign_status}</p>
                      <p className="text-slate-500">Requested ₦{row.amount_needed} &middot; Verified ₦{row.verified} &middot; Disbursed ₦{row.recorded_disbursed}</p>
                    </div>
                  ))}
                </div>
                {reviewRequiredIds.length > 0 && (
                  <div className="space-y-1.5">
                    <div className="flex items-start gap-1.5 p-2 bg-amber-50 dark:bg-amber-950/30 rounded-lg border border-amber-200 dark:border-amber-800">
                      <AlertTriangle className="h-3.5 w-3.5 text-amber-600 shrink-0 mt-0.5" />
                      <p className="text-xs font-semibold text-amber-800 dark:text-amber-300">Potential duplicate assistance &mdash; justification required for approval.</p>
                    </div>
                    <label htmlFor="duplicate-review-note" className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                      Justification note <span className="text-red-500">*</span>
                      <span className="font-normal text-slate-500 ml-1">(20–500 characters; omit medical details)</span>
                    </label>
                    <textarea
                      id="duplicate-review-note"
                      value={duplicateReviewNote}
                      onChange={e => setDuplicateReviewNote(e.target.value)}
                      minLength={20} maxLength={500} rows={3}
                      required={decision === 'approve'}
                      placeholder="Explain why this is a distinct or legitimate repeat support need..."
                      className="w-full px-3 py-2 text-xs rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-slate-800 dark:text-slate-100 focus:ring-2 focus:ring-blue-500/30 focus:border-blue-500 outline-none resize-none transition-all"
                    />
                  </div>
                )}
              </section>
            ) : (
              <p className="text-xs text-slate-500 dark:text-slate-400 flex items-center gap-1.5">
                <CheckCircle className="h-3.5 w-3.5 text-blue-500" />
                No other recorded applications for this student.
              </p>
            )}
          </GroupCard>
        </div>

        {/* Right column: decision panel */}
        <div className="space-y-4">
          <div className="bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 p-5 shadow-sm space-y-4">
            <h4 className="font-bold text-slate-800 dark:text-slate-100 text-sm border-b border-slate-100 dark:border-slate-800 pb-3">Audit Decision</h4>

            <div className="grid grid-cols-2 gap-2">
              <button type="button" aria-pressed={decision === 'approve'} onClick={() => setDecision('approve')}
                className={`py-2.5 rounded-xl text-xs font-bold border transition-all cursor-pointer ${decision === 'approve' ? 'bg-blue-50 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300 border-blue-400 dark:border-blue-700' : 'bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 text-slate-500 dark:text-slate-400 hover:border-slate-300'}`}>
                Approve
              </button>
              <button type="button" aria-pressed={decision === 'reject'} onClick={() => setDecision('reject')}
                className={`py-2.5 rounded-xl text-xs font-bold border transition-all cursor-pointer ${decision === 'reject' ? 'bg-red-50 dark:bg-red-900/20 text-red-700 dark:text-red-400 border-red-300 dark:border-red-800' : 'bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 text-slate-500 dark:text-slate-400 hover:border-slate-300'}`}>
                Decline
              </button>
            </div>

            <div className="space-y-1">
              <label htmlFor="decision-reason" className="block text-xs font-semibold text-slate-600 dark:text-slate-400">
                Decision Comment / Notes <span className="text-red-500">*</span>
              </label>
              <textarea
                id="decision-reason"
                placeholder={decision === 'approve'
                  ? (isTuition
                      ? 'Record the reviewed disability-related connection for tuition assistance (minimum 20 characters; financial hardship alone is not sufficient).'
                      : 'Record the verified basis for approval (minimum 20 characters).')
                  : 'Provide a clear rejection reason visible to the student.'}
                value={reason}
                onChange={e => setReason(e.target.value)}
                rows={5}
                className="w-full px-3 py-2 text-xs bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-700 rounded-xl focus:ring-2 focus:ring-blue-500/30 focus:border-blue-500 focus:bg-white dark:focus:bg-slate-900 outline-none text-slate-800 dark:text-slate-100 resize-none transition-all"
              />
              {isTuition && (
                <p className="text-[10px] text-amber-600 dark:text-amber-400 font-medium">
                  Tuition request: Explanation must document the disability-related accommodation or barrier (min 20 chars).
                </p>
              )}
            </div>

            {decision === 'approve' && missingApprovalChecks.length > 0 && (
              <div className="rounded-xl border border-amber-200 dark:border-amber-800 bg-amber-50 dark:bg-amber-950/20 p-3 space-y-1.5">
                <div className="flex items-center gap-1.5">
                  <Lock className="h-3.5 w-3.5 text-amber-600 dark:text-amber-400 shrink-0" />
                  <p className="text-xs font-bold text-amber-800 dark:text-amber-300">
                    Approval blocked &mdash; {missingApprovalChecks.length} item{missingApprovalChecks.length !== 1 ? 's' : ''} remaining
                  </p>
                </div>
                <ul className="space-y-1 pl-1">
                  {missingApprovalChecks.slice(0, 4).map((item, idx) => (
                    <li key={idx} className="text-[11px] text-amber-700 dark:text-amber-400 flex items-start gap-1">
                      <span className="shrink-0">&bull;</span> {item}
                    </li>
                  ))}
                  {missingApprovalChecks.length > 4 && (
                    <li className="text-[11px] text-amber-600 dark:text-amber-500 italic">
                      ...and {missingApprovalChecks.length - 4} more
                    </li>
                  )}
                </ul>
              </div>
            )}

            <div className="space-y-2 pt-1">
              <button
                type="button"
                disabled={saving}
                onClick={e => handleSubmit(e, true)}
                className="w-full py-2.5 border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 hover:bg-slate-50 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-300 rounded-xl text-xs font-semibold disabled:opacity-50 cursor-pointer transition-all"
              >
                Save progress without decision
              </button>
              <button
                type="submit"
                disabled={saving || (decision === 'approve' && !isApprovalReady)}
                className={`w-full py-2.5 rounded-xl text-xs font-bold flex items-center justify-center gap-1.5 cursor-pointer transition-all shadow-md ${
                  decision === 'approve'
                    ? 'bg-blue-600 hover:bg-blue-700 disabled:bg-blue-300 dark:disabled:bg-blue-900 text-white shadow-blue-500/20'
                    : 'bg-red-600 hover:bg-red-700 disabled:bg-red-300 text-white shadow-red-500/20'
                } disabled:cursor-not-allowed`}
              >
                <Send className="h-3.5 w-3.5" />
                {saving ? 'Submitting...' : decision === 'approve' ? 'Commit Approval' : 'Commit Rejection'}
              </button>
            </div>

            <p className="text-xs text-slate-400 dark:text-slate-600 text-center">
              Rejection does not require a completed checklist.
              Approval requires verified evidence or authorized institutional alternatives.
            </p>
          </div>

          {/* Request status card */}
          <div className="bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 p-4 shadow-sm space-y-2">
            <p className="text-xs font-bold text-slate-700 dark:text-slate-300">Request Status</p>
            <div className="space-y-1.5">
              {[
                ['Application', request?.application_status?.replaceAll('_', ' ')],
                ['Campaign',    request?.campaign_status],
                ['Purpose',     request?.purpose],
                ['Amount',      request?.amount_needed ? `₦${request.amount_needed}` : '—'],
              ].map(([label, value]) => (
                <div key={label} className="flex items-center justify-between">
                  <span className="text-xs text-slate-500 dark:text-slate-400">{label}</span>
                  <span className="text-xs font-semibold text-slate-700 dark:text-slate-300 text-right max-w-xs truncate capitalize">{value}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </form>
    </div>
  );
};

export default AdminChecklist;
"""

TARGET.write_text(CONTENT, encoding="utf-8")
print(f"Wrote {len(CONTENT)} bytes to {TARGET}")
