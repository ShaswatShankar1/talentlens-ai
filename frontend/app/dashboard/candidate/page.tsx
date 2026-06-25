"use client";

import React, { useState, useEffect } from "react";
import DashboardShell from "../../../components/DashboardShell";
import { useUserStore } from "../../../store/store";
import { 
  UploadCloud, FileText, Sparkles, CheckCircle2, 
  AlertTriangle, ArrowRight, RefreshCw, AlertCircle 
} from "lucide-react";

export default function CandidateDashboard() {
  const { token, name } = useUserStore();
  
  const [jobs, setJobs] = useState<any[]>([]);
  const [selectedJobId, setSelectedJobId] = useState("");
  const [file, setFile] = useState<File | null>(null);
  
  const [uploading, setUploading] = useState(false);
  const [processing, setProcessing] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  
  // Evaluation Result state
  const [evaluation, setEvaluation] = useState<any>(null);
  const [pollingInterval, setPollingInterval] = useState<any>(null);

  // Fetch jobs for dropdown on mount
  useEffect(() => {
    if (!token) return;
    const fetchJobs = async () => {
      try {
        const res = await fetch("http://localhost:8000/api/v1/jobs", {
          headers: { Authorization: `Bearer ${token}` }
        });
        if (res.ok) {
          const data = await res.json();
          setJobs(data);
          if (data.length > 0) {
            setSelectedJobId(data[0].id);
          }
        }
      } catch (e) {
        console.error("Failed to load jobs");
      }
    };
    
    const checkExistingAnalysis = async () => {
      try {
        // We attempt to fetch any existing evaluation for this candidate user.
        // First we need the candidate profile to get candidate id.
        // The easiest way is calling the analysis endpoint using user id.
        // For simplicity, we query the endpoint. If it returns 404, they haven't uploaded yet.
        // But since the endpoint needs candidate_id, we need to handle it.
        // If they upload, the backend returns candidate_id, which we can poll.
      } catch (e) {}
    };

    fetchJobs();
    checkExistingAnalysis();
  }, [token]);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      setFile(e.target.files[0]);
      setError("");
      setSuccess("");
    }
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      setError("Please select a resume file first.");
      return;
    }
    if (!selectedJobId) {
      setError("Please select a target job opening.");
      return;
    }

    setUploading(true);
    setError("");
    setSuccess("");
    setEvaluation(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(`http://localhost:8000/api/v1/resume/upload?job_id=${selectedJobId}`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`
        },
        body: formData
      });

      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.detail || "Upload failed");
      }

      setUploading(false);
      setProcessing(true);
      setSuccess("Resume uploaded successfully! Calibrating semantic screening scores...");

      // Start polling the analysis endpoint for results
      const candidateId = data.candidate_id;
      pollAnalysisResult(candidateId);

    } catch (err: any) {
      setError(err.message || "File upload failed. Please try again.");
      setUploading(false);
    }
  };

  const pollAnalysisResult = (candidateId: string) => {
    const interval = setInterval(async () => {
      try {
        const response = await fetch(`http://localhost:8000/api/v1/analysis/${candidateId}`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        if (response.ok) {
          const data = await response.json();
          setEvaluation(data);
          setProcessing(false);
          setSuccess("Analysis complete! Review your Resume Intelligence Report below.");
          clearInterval(interval);
        }
      } catch (err) {
        // Ignore errors during polling (still processing)
      }
    }, 1500);
    setPollingInterval(interval);
  };

  // Clean up interval on unmount
  useEffect(() => {
    return () => {
      if (pollingInterval) clearInterval(pollingInterval);
    };
  }, [pollingInterval]);

  return (
    <DashboardShell>
      <div className="space-y-8 animate-in fade-in duration-300">
        
        {/* HEADER */}
        <div>
          <h2 className="text-2xl font-black tracking-tight text-slate-900 dark:text-white">
            Welcome to your TalentLens Workspace, {name}
          </h2>
          <p className="text-xs text-slate-500 mt-1 font-medium">
            Upload your resume, analyze your ATS compatibility score, and receive AI-suggested rewrites.
          </p>
        </div>

        {/* UPLOAD PANEL & INSTRUCTION */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          
          {/* Uploader Card */}
          <div className="lg:col-span-5 bg-white dark:bg-slate-900 rounded-3xl border border-border-light dark:border-border-dark p-6 shadow-sm space-y-5">
            <div>
              <h3 className="text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider">Apply for active roles</h3>
              <p className="text-[10px] text-slate-400 mt-0.5">Select a job opening and upload your CV (PDF, DOCX, or TXT)</p>
            </div>

            {error && (
              <div className="p-3.5 rounded-xl bg-red-500/10 border border-red-500/20 text-xs text-red-400 font-semibold text-center flex items-center justify-center gap-2">
                <AlertCircle className="w-4 h-4 shrink-0" />
                <span>{error}</span>
              </div>
            )}

            {success && (
              <div className={`p-3.5 rounded-xl text-xs font-semibold text-center border ${
                processing 
                  ? "bg-indigo-500/10 border-indigo-500/25 text-brand-600 dark:text-brand-400 animate-pulse" 
                  : "bg-emerald-500/10 border-emerald-500/25 text-emerald-600 dark:text-emerald-400"
              }`}>
                {success}
              </div>
            )}

            <form onSubmit={handleUpload} className="space-y-4">
              
              {/* Job Selector */}
              <div className="space-y-1.5">
                <label className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Select Target Job</label>
                {jobs.length === 0 ? (
                  <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 text-xs text-slate-400 text-center border border-dashed">
                    No active jobs found. Please wait for hiring managers to post roles.
                  </div>
                ) : (
                  <select
                    value={selectedJobId}
                    onChange={(e) => setSelectedJobId(e.target.value)}
                    className="w-full px-4 py-3 rounded-xl border border-border-light dark:border-border-dark bg-slate-50 dark:bg-slate-950 text-xs text-slate-900 dark:text-slate-100 focus:outline-none focus:border-brand-500 transition-all"
                  >
                    {jobs.map((job) => (
                      <option key={job.id} value={job.id}>{job.title}</option>
                    ))}
                  </select>
                )}
              </div>

              {/* Drag Drop Box */}
              <div className="border-2 border-dashed border-border-light dark:border-border-dark hover:border-brand-500/40 rounded-2xl p-8 text-center transition-colors relative bg-slate-50/50 dark:bg-slate-950/20 cursor-pointer">
                <input
                  type="file"
                  required
                  accept=".pdf,.docx,.doc,.txt"
                  onChange={handleFileChange}
                  className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                />
                <div className="space-y-3 flex flex-col items-center justify-center">
                  <div className="w-12 h-12 rounded-xl bg-brand-500/5 text-brand-600 dark:text-brand-400 flex items-center justify-center border border-brand-500/10">
                    <UploadCloud className="w-6 h-6 animate-bounce" />
                  </div>
                  <div>
                    <p className="text-xs font-bold text-slate-700 dark:text-slate-300">
                      {file ? file.name : "Drag & Drop or click to browse"}
                    </p>
                    <p className="text-[10px] text-slate-400 mt-1">Supports PDF, DOCX, TXT (Max 10MB)</p>
                  </div>
                </div>
              </div>

              <button
                type="submit"
                disabled={uploading || processing || jobs.length === 0}
                className="w-full py-3.5 rounded-xl text-xs font-bold bg-brand-600 hover:bg-brand-700 text-white shadow-lg shadow-indigo-500/15 hover:shadow-indigo-500/25 transition-all flex items-center justify-center gap-2"
              >
                {uploading ? (
                  <>Uploading Resume...</>
                ) : processing ? (
                  <>
                    <RefreshCw className="w-4 h-4 animate-spin" />
                    Running Semantic Diagnostics...
                  </>
                ) : (
                  <>
                    Submit and Run AI Audit
                    <ArrowRight className="w-4.5 h-4.5" />
                  </>
                )}
              </button>

            </form>
          </div>

          {/* Right Column: AI Resume Intelligence report (rendered once complete) */}
          <div className="lg:col-span-7 space-y-6">
            {!evaluation && !processing && (
              <div className="p-12 text-center border border-dashed border-border-light dark:border-border-dark rounded-3xl bg-slate-50/50 dark:bg-slate-900/10 space-y-4 flex flex-col items-center justify-center min-h-[360px]">
                <FileText className="w-12 h-12 text-slate-300 dark:text-slate-700" />
                <div className="space-y-1">
                  <h4 className="text-sm font-bold text-slate-800 dark:text-slate-200">No Screening Profile Active</h4>
                  <p className="text-xs text-slate-400 max-w-sm mx-auto">
                    Once you upload your resume for a job opening, our AI engine will generate a comprehensive ATS score, skill coverage report, and STAR rewrite recommendations.
                  </p>
                </div>
              </div>
            )}

            {processing && (
              <div className="p-12 text-center border border-dashed border-brand-500/20 rounded-3xl bg-indigo-500/5 space-y-4 flex flex-col items-center justify-center min-h-[360px]">
                <RefreshCw className="w-12 h-12 text-brand-600 dark:text-brand-400 animate-spin" />
                <div className="space-y-1 animate-pulse">
                  <h4 className="text-sm font-bold text-slate-800 dark:text-slate-200">Processing Pipeline Active</h4>
                  <p className="text-xs text-slate-400 max-w-xs mx-auto">
                    Executing text extraction, standardizing skill vectors, calculating similarity indexes, and mapping career timelines...
                  </p>
                </div>
              </div>
            )}

            {/* LIVE EVALUATION REPORT */}
            {evaluation && (
              <div className="space-y-6 animate-in fade-in duration-500">
                
                {/* Core score cards */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div className="p-6 rounded-2xl border border-border-light dark:border-border-dark bg-white dark:bg-slate-900 flex items-center justify-between">
                    <div className="space-y-1">
                      <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">ATS Score</span>
                      <p className="text-3xl font-black text-brand-600 dark:text-brand-400">{evaluation.ats_score}%</p>
                    </div>
                    <div className="w-12 h-12 rounded-xl bg-brand-500/5 border border-brand-500/10 flex items-center justify-center font-bold text-brand-600 dark:text-brand-400">
                      ATS
                    </div>
                  </div>

                  <div className="p-6 rounded-2xl border border-border-light dark:border-border-dark bg-white dark:bg-slate-900 flex items-center justify-between">
                    <div className="space-y-1">
                      <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Semantic Fit</span>
                      <p className="text-3xl font-black text-indigo-600 dark:text-indigo-400">{evaluation.fit_score}%</p>
                    </div>
                    <div className="w-12 h-12 rounded-xl bg-indigo-500/5 border border-indigo-500/10 flex items-center justify-center font-bold text-brand-600 dark:text-brand-400">
                      FIT
                    </div>
                  </div>
                </div>

                {/* AI Summary Card */}
                <div className="p-6 rounded-3xl border border-border-light dark:border-border-dark bg-white dark:bg-slate-900 shadow-sm space-y-3">
                  <h3 className="text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider flex items-center gap-1">
                    <Sparkles className="w-4 h-4 text-brand-500" /> AI Screen Summary
                  </h3>
                  <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed bg-slate-50 dark:bg-slate-950/20 p-4 rounded-xl">
                    {evaluation.explanation.summary}
                  </p>
                </div>

                {/* Missing Skills Indicator */}
                <div className="p-6 rounded-3xl border border-border-light dark:border-border-dark bg-white dark:bg-slate-900 shadow-sm space-y-4">
                  <h3 className="text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider">Priority Skill Additions</h3>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div className="space-y-1.5">
                      <span className="text-[10px] font-bold text-red-500 uppercase tracking-wider">High Priority Keywords</span>
                      <div className="flex flex-wrap gap-1.5">
                        {evaluation.improvement_suggestions.keyword_suggestions.high_priority.length === 0 ? (
                          <span className="text-xs text-slate-400 italic">None - All critical skills covered!</span>
                        ) : (
                          evaluation.improvement_suggestions.keyword_suggestions.high_priority.map((kw: string) => (
                            <span key={kw} className="px-2.5 py-1 rounded-lg text-xs font-bold bg-red-500/10 text-red-600 dark:text-red-400 border border-red-500/20">
                              + {kw}
                            </span>
                          ))
                        )}
                      </div>
                    </div>

                    <div className="space-y-1.5">
                      <span className="text-[10px] font-bold text-amber-500 uppercase tracking-wider">Medium Priority Keywords</span>
                      <div className="flex flex-wrap gap-1.5">
                        {evaluation.improvement_suggestions.keyword_suggestions.medium_priority.length === 0 ? (
                          <span className="text-xs text-slate-400 italic">None - Excellent coverage!</span>
                        ) : (
                          evaluation.improvement_suggestions.keyword_suggestions.medium_priority.map((kw: string) => (
                            <span key={kw} className="px-2.5 py-1 rounded-lg text-xs font-bold bg-amber-500/10 text-amber-600 dark:text-amber-400 border border-amber-500/20">
                              + {kw}
                            </span>
                          ))
                        )}
                      </div>
                    </div>
                  </div>
                </div>

                {/* Strengths vs Gaps */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="p-5 rounded-2xl border border-emerald-500/10 bg-emerald-500/5 space-y-3">
                    <h4 className="text-xs font-bold text-emerald-700 dark:text-emerald-400 uppercase tracking-wide flex items-center gap-1.5">
                      <CheckCircle2 className="w-4 h-4 text-emerald-500" /> Strengths
                    </h4>
                    <ul className="space-y-1.5">
                      {evaluation.explanation.strengths.slice(0, 3).map((str: string, idx: number) => (
                        <li key={idx} className="text-[11px] text-slate-600 dark:text-slate-300 leading-relaxed pl-1.5 border-l border-emerald-500/20">
                          {str}
                        </li>
                      ))}
                    </ul>
                  </div>

                  <div className="p-5 rounded-2xl border border-red-500/10 bg-red-500/5 space-y-3">
                    <h4 className="text-xs font-bold text-red-700 dark:text-red-400 uppercase tracking-wide flex items-center gap-1.5">
                      <AlertTriangle className="w-4 h-4 text-red-500" /> Mismatch Areas
                    </h4>
                    <ul className="space-y-1.5">
                      {evaluation.explanation.gaps.slice(0, 3).map((gap: string, idx: number) => (
                        <li key={idx} className="text-[11px] text-slate-600 dark:text-slate-300 leading-relaxed pl-1.5 border-l border-red-500/20">
                          {gap}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>

                {/* STAR Bullet Point Rewrites */}
                <div className="space-y-4">
                  <h3 className="text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider">STAR Resume Rewrite Advice</h3>
                  <div className="space-y-4">
                    {evaluation.improvement_suggestions.bullet_rewrites.map((rw: any, idx: number) => (
                      <div key={idx} className="border border-border-light dark:border-border-dark rounded-2xl overflow-hidden shadow-sm">
                        <div className="px-4 py-2 bg-slate-50 dark:bg-slate-950/20 border-b border-border-light dark:border-border-dark flex justify-between text-[10px] font-bold text-slate-400">
                          <span>SECTION CORRECTION {idx + 1}</span>
                          <span className="text-brand-600 dark:text-brand-400">STAR FRAMEWORK</span>
                        </div>
                        <div className="p-4 grid grid-cols-1 md:grid-cols-2 gap-4 bg-white dark:bg-slate-900">
                          <div className="space-y-1">
                            <span className="text-[10px] font-bold text-red-500 uppercase tracking-wider">Your Weak Bullet</span>
                            <p className="text-[11px] text-slate-500 line-through leading-relaxed bg-red-500/5 p-2.5 rounded-lg border border-red-500/10">
                              "{rw.original}"
                            </p>
                          </div>
                          <div className="space-y-1">
                            <span className="text-[10px] font-bold text-emerald-500 uppercase tracking-wider">AI Suggested Upgrade</span>
                            <p className="text-[11px] text-slate-800 dark:text-slate-200 font-semibold leading-relaxed bg-emerald-500/5 p-2.5 rounded-lg border border-emerald-500/10">
                              "{rw.improved}"
                            </p>
                          </div>
                        </div>
                        <div className="px-4 py-2.5 bg-slate-50/50 dark:bg-slate-950/10 border-t border-border-light dark:border-border-dark text-[10px] text-slate-500 leading-relaxed">
                          <strong>Rationale:</strong> {rw.rationale}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

              </div>
            )}
          </div>

        </div>

      </div>
    </DashboardShell>
  );
}
