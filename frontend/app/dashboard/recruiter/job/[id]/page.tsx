"use client";

import React, { useState, useEffect } from "react";
import DashboardShell from "../../../../components/DashboardShell";
import ResumeIntelligenceModal from "../../../../components/ResumeIntelligenceModal";
import { useParams, useRouter } from "next/navigation";
import { useUserStore, useAppState } from "../../../../store/store";
import { 
  ArrowLeft, ShieldAlert, Sparkles, AlertCircle, 
  CheckCircle, XCircle, Search, Filter 
} from "lucide-react";

export default function JobLeaderboard() {
  const { id } = useParams();
  const { token } = useUserStore();
  const { blindRecruitment } = useAppState();
  const router = useRouter();

  const [job, setJob] = useState<any>(null);
  const [candidates, setCandidates] = useState<any[]>([]);
  const [filteredCandidates, setFilteredCandidates] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  
  // Filtering states
  const [statusFilter, setStatusFilter] = useState<string>("all");
  const [searchQuery, setSearchQuery] = useState<string>(" ");

  // Modal states
  const [selectedEval, setSelectedEval] = useState<any>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  const fetchLeaderboard = async () => {
    if (!token || !id) return;
    try {
      // 1. Fetch Job Info
      const jobResponse = await fetch(`http://localhost:8000/api/v1/jobs/${id}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (!jobResponse.ok) throw new Error("Failed to load job requirements.");
      const jobData = await jobResponse.json();
      setJob(jobData);

      // 2. Fetch Leaderboard
      const leaderboardResponse = await fetch(`http://localhost:8000/api/v1/analysis/job/${id}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (!leaderboardResponse.ok) throw new Error("Failed to load applicants.");
      const leaderboardData = await leaderboardResponse.json();
      setCandidates(leaderboardData);
      setFilteredCandidates(leaderboardData);
    } catch (err: any) {
      setError(err.message || "Failed to load candidate leaderboard.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLeaderboard();
  }, [id, token]);

  // Handle Filtering & Searching
  useEffect(() => {
    let result = [...candidates];
    
    // Filter by Status
    if (statusFilter !== "all") {
      result = result.filter(c => c.status === statusFilter);
    }
    
    // Filter by Name search (Only if blind recruitment is off)
    const trimmedQuery = searchQuery.trim().toLowerCase();
    if (trimmedQuery && !blindRecruitment) {
      result = result.filter(c => 
        c.candidate.name.toLowerCase().includes(trimmedQuery) ||
        c.candidate.email.toLowerCase().includes(trimmedQuery)
      );
    }
    
    setFilteredCandidates(result);
  }, [searchQuery, statusFilter, candidates, blindRecruitment]);

  // Handle Status Update (Shortlist / Reject)
  const handleStatusUpdate = async (e: React.MouseEvent, evalId: string, newStatus: "shortlisted" | "rejected") => {
    e.stopPropagation(); // Avoid opening the modal
    try {
      const response = await fetch(`http://localhost:8000/api/v1/analysis/${evalId}/status`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({ status: newStatus })
      });
      
      if (!response.ok) throw new Error("Could not update candidate status.");
      
      // Update local state
      setCandidates(prev => 
        prev.map(c => c.id === evalId ? { ...c, status: newStatus } : c)
      );
    } catch (err: any) {
      alert(err.message || "Status update failed.");
    }
  };

  return (
    <DashboardShell>
      <div className="space-y-8 animate-in fade-in duration-300">
        
        {/* BACK NAVIGATION & JOB DETAILS */}
        <div className="space-y-4">
          <button
            onClick={() => router.push("/dashboard/recruiter")}
            className="flex items-center gap-2 text-xs font-semibold text-slate-500 hover:text-slate-800 dark:hover:text-slate-200 transition-colors"
          >
            <ArrowLeft className="w-4 h-4" /> Back to command center
          </button>

          {job && (
            <div className="p-6 rounded-3xl border border-border-light dark:border-border-dark bg-white dark:bg-slate-900 shadow-sm space-y-4">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div>
                  <span className="text-[10px] font-bold text-brand-600 dark:text-brand-400 uppercase tracking-widest bg-brand-500/5 px-2 py-0.5 rounded border border-brand-500/10">
                    Active Leaderboard
                  </span>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white mt-1.5">{job.title}</h2>
                </div>
                <div className="text-xs text-slate-500 font-medium">
                  Experience Target: {job.experience_min} - {job.experience_max} years • Required: {job.education_required}
                </div>
              </div>
              
              {/* Requirements tags */}
              <div className="flex flex-wrap gap-1.5 pt-2">
                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider self-center mr-2">Required Skills:</span>
                {job.required_skills.map((skill: string) => (
                  <span key={skill} className="px-2.5 py-1 rounded-lg text-xs font-semibold bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300">
                    {skill}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* BLIND COMPLIANCE ALERT BANNER */}
        {blindRecruitment && (
          <div className="p-4 rounded-2xl bg-emerald-500/5 border border-emerald-500/10 text-xs text-emerald-600 dark:text-emerald-400 flex items-center gap-3 shadow-sm">
            <ShieldAlert className="w-5 h-5 text-emerald-500 animate-pulse" />
            <span>
              <strong>Compliance Mode: Blind Recruitment Activated</strong>. Candidate names, contact handles, universities, and geographic profiles are automatically masked to ensure pure meritocratic screening based on skills, project scopes, and professional tenure.
            </span>
          </div>
        )}

        {/* CONTROLS (SEARCH & FILTER) */}
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
          
          {/* Search bar (masked if blind recruitment active) */}
          <div className="w-full sm:w-80 relative">
            <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
            <input
              type="text"
              disabled={blindRecruitment}
              value={blindRecruitment ? "" : searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder={blindRecruitment ? "Search disabled in Blind Mode" : "Search by candidate name or email..."}
              className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-border-light dark:border-border-dark bg-white dark:bg-slate-900 text-xs focus:outline-none focus:border-brand-500 disabled:bg-slate-50 dark:disabled:bg-slate-950/50 disabled:text-slate-400 transition-all"
            />
          </div>

          {/* Filter tabs */}
          <div className="flex items-center gap-2 w-full sm:w-auto overflow-x-auto pb-1 sm:pb-0">
            {[
              { id: "all", label: "All Applicants" },
              { id: "pending", label: "Pending Screening" },
              { id: "shortlisted", label: "Shortlisted Matches" },
              { id: "rejected", label: "Rejected Gaps" }
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setStatusFilter(tab.id)}
                className={`px-4 py-2 rounded-xl text-xs font-semibold border whitespace-nowrap transition-all duration-200 ${
                  statusFilter === tab.id
                    ? "bg-brand-600 border-brand-600 text-white shadow-md shadow-indigo-500/10 scale-[1.02]"
                    : "bg-white dark:bg-slate-900 border-border-light dark:border-border-dark text-slate-500 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800"
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>

        </div>

        {/* LEADERBOARD TABLE */}
        <div className="border border-border-light dark:border-border-dark rounded-3xl overflow-hidden bg-white dark:bg-slate-900 shadow-sm">
          {loading ? (
            <div className="py-24 text-center text-xs text-slate-400 font-medium">
              Calibrating semantic candidate scores...
            </div>
          ) : error ? (
            <div className="py-24 text-center flex flex-col items-center gap-2">
              <AlertCircle className="w-8 h-8 text-red-500" />
              <p className="text-xs text-red-600 dark:text-red-400 font-semibold">{error}</p>
            </div>
          ) : filteredCandidates.length === 0 ? (
            <div className="py-24 text-center text-xs text-slate-400">
              No applicants match the selected filters.
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="bg-slate-50/50 dark:bg-slate-900/50 text-[10px] font-bold text-slate-400 uppercase border-b border-border-light dark:border-border-dark">
                    <th className="py-4.5 px-6 text-center w-16">Rank</th>
                    <th className="py-4.5 px-6">Candidate Details</th>
                    <th className="py-4.5 px-6 text-center">ATS Score</th>
                    <th className="py-4.5 px-6 text-center">Job Fit Score</th>
                    <th className="py-4.5 px-6 text-center">Screening Status</th>
                    <th className="py-4.5 px-6 text-right w-48">Evaluation Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border-light dark:divide-border-dark">
                  {filteredCandidates.map((c, idx) => {
                    const candidateName = blindRecruitment 
                      ? `Candidate #TL-${c.candidate.id.substring(0, 6).toUpperCase()}` 
                      : c.candidate.name;
                    
                    const candidateMeta = blindRecruitment 
                      ? "Confidential US • masked-compliance@talentlens.ai"
                      : `${c.candidate.parsed_data?.personal_info?.location || "Location Unknown"} • ${c.candidate.email}`;

                    return (
                      <tr 
                        key={c.id} 
                        onClick={() => {
                          setSelectedEval(c);
                          setIsModalOpen(true);
                        }}
                        className="hover:bg-slate-50/45 dark:hover:bg-slate-850/20 transition-all duration-150 cursor-pointer group"
                      >
                        {/* Rank */}
                        <td className="py-4 px-6 text-center font-bold text-slate-400 group-hover:text-brand-500 transition-colors">
                          #{idx + 1}
                        </td>
                        
                        {/* Details */}
                        <td className="py-4 px-6">
                          <div>
                            <p className="text-sm font-bold text-slate-950 dark:text-white group-hover:text-brand-500 transition-colors">
                              {candidateName}
                            </p>
                            <p className="text-[10px] text-slate-400 font-medium mt-0.5">
                              {candidateMeta}
                            </p>
                          </div>
                        </td>

                        {/* ATS Score */}
                        <td className="py-4 px-6 text-center font-bold text-slate-700 dark:text-slate-300">
                          {c.ats_score}%
                        </td>

                        {/* Fit Score */}
                        <td className="py-4 px-6 text-center">
                          <span className={`px-2.5 py-1 rounded-lg text-xs font-black ${
                            c.fit_score >= 80 
                              ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                              : c.fit_score >= 65
                                ? "bg-brand-500/10 text-brand-600 dark:text-brand-400"
                                : "bg-red-500/10 text-red-600 dark:text-red-400"
                          }`}>
                            {c.fit_score}%
                          </span>
                        </td>

                        {/* Status */}
                        <td className="py-4 px-6 text-center">
                          <span className={`px-2 py-0.5 rounded-md text-[10px] font-bold uppercase tracking-wide border ${
                            c.status === "shortlisted"
                              ? "bg-emerald-500/5 border-emerald-500/10 text-emerald-600"
                              : c.status === "rejected"
                                ? "bg-red-500/5 border-red-500/10 text-red-600"
                                : "bg-yellow-500/5 border-yellow-500/10 text-yellow-600"
                          }`}>
                            {c.status}
                          </span>
                        </td>

                        {/* Actions */}
                        <td className="py-4 px-6 text-right">
                          <div className="flex justify-end gap-2">
                            {c.status !== "shortlisted" && (
                              <button
                                onClick={(e) => handleStatusUpdate(e, c.id, "shortlisted")}
                                className="w-8 h-8 rounded-lg bg-emerald-500/10 border border-emerald-500/10 text-emerald-600 hover:bg-emerald-500/20 flex items-center justify-center transition-all"
                                title="Shortlist Match"
                              >
                                <CheckCircle className="w-4 h-4" />
                              </button>
                            )}
                            {c.status !== "rejected" && (
                              <button
                                onClick={(e) => handleStatusUpdate(e, c.id, "rejected")}
                                className="w-8 h-8 rounded-lg bg-red-500/10 border border-red-500/10 text-red-600 hover:bg-red-500/20 flex items-center justify-center transition-all"
                                title="Reject Candidate"
                              >
                                <XCircle className="w-4 h-4" />
                              </button>
                            )}
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>

      </div>

      {/* DETAIL INTELLIGENCE REPORT MODAL OVERLAY */}
      {selectedEval && (
        <ResumeIntelligenceModal
          isOpen={isModalOpen}
          onClose={() => {
            setIsModalOpen(false);
            setSelectedEval(null);
          }}
          candidateEvaluation={selectedEval}
        />
      )}
    </DashboardShell>
  );
}
