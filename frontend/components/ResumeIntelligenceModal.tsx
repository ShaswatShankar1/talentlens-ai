"use client";

import React, { useState } from "react";
import { useAppState } from "../store/store";
import { 
  X, CheckCircle2, AlertTriangle, HelpCircle, 
  Sparkles, ShieldAlert, Award, Calendar, BookOpen, Clock 
} from "lucide-react";

interface ModalProps {
  isOpen: boolean;
  onClose: () => void;
  candidateEvaluation: any; // Complete evaluation object with candidate details
}

export default function ResumeIntelligenceModal({ isOpen, onClose, candidateEvaluation }: ModalProps) {
  const { blindRecruitment } = useAppState();
  const [activeTab, setActiveTab] = useState<"match" | "integrity" | "interview" | "optimize">("match");

  if (!isOpen || !candidateEvaluation) return null;

  const { 
    ats_score, fit_score, breakdown, skills_matching, 
    experience_metrics, explanation, fraud_report, 
    interview_questions, improvement_suggestions, candidate, status 
  } = candidateEvaluation;

  // Blinding Logic
  const displayName = blindRecruitment ? `Candidate #TL-${candidate.id.substring(0, 6).toUpperCase()}` : candidate.name;
  const displayEmail = blindRecruitment ? "••••••••@talentlens.ai (Blinded)" : candidate.email;
  const displayPhone = blindRecruitment ? "+1 (•••) •••-•••• (Blinded)" : (candidate.parsed_data?.personal_info?.phone || "Not provided");
  const displayLocation = blindRecruitment ? "Confidential, US (Blinded)" : (candidate.parsed_data?.personal_info?.location || "Not provided");
  
  // Blind social links
  const hasLinkedin = !!candidate.parsed_data?.personal_info?.linkedin;
  const hasGithub = !!candidate.parsed_data?.personal_info?.github;
  const displayLinkedin = blindRecruitment ? "#" : candidate.parsed_data?.personal_info?.linkedin;
  const displayGithub = blindRecruitment ? "#" : candidate.parsed_data?.personal_info?.github;

  return (
    <div className="fixed inset-0 bg-slate-900/40 backdrop-blur-md z-50 flex items-center justify-center p-4 overflow-y-auto">
      
      {/* Modal Wrapper */}
      <div className="bg-white dark:bg-slate-900 rounded-3xl border border-border-light dark:border-border-dark w-full max-w-5xl shadow-2xl max-h-[90vh] overflow-hidden flex flex-col transition-all duration-300 animate-in fade-in zoom-in-95 duration-200">
        
        {/* MODAL HEADER */}
        <div className="px-8 py-6 border-b border-border-light dark:border-border-dark flex items-center justify-between bg-slate-50/50 dark:bg-slate-900/50">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-2xl bg-gradient-to-tr from-brand-500 to-indigo-600 flex items-center justify-center text-white font-bold text-lg shadow-lg shadow-indigo-500/10">
              {displayName[0]}
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h2 className="text-xl font-bold text-slate-900 dark:text-white">{displayName}</h2>
                {fraud_report?.has_flags && (
                  <span className="flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-amber-500/10 text-amber-600 dark:text-amber-400 border border-amber-500/20">
                    <AlertTriangle className="w-3 h-3" /> Integrity Flag
                  </span>
                )}
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400 font-medium mt-0.5">
                {displayLocation} • {displayEmail}
              </p>
            </div>
          </div>
          <button 
            onClick={onClose} 
            className="w-8 h-8 rounded-full hover:bg-slate-100 dark:hover:bg-slate-800 flex items-center justify-center text-slate-500 dark:text-slate-400 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* DUAL PANE LAYOUT */}
        <div className="flex-1 overflow-hidden flex flex-col md:flex-row">
          
          {/* LEFT PANEL: RESUME SUMMARY */}
          <div className="w-full md:w-80 border-r border-border-light dark:border-border-dark p-6 overflow-y-auto bg-slate-50/30 dark:bg-slate-950/20 space-y-6">
            
            {/* Blind Compliance Shield Info */}
            {blindRecruitment && (
              <div className="p-4 rounded-2xl bg-emerald-500/5 border border-emerald-500/10 text-[11px] text-emerald-600 dark:text-emerald-400 flex gap-2">
                <ShieldAlert className="w-4.5 h-4.5 shrink-0 text-emerald-500" />
                <span>
                  <strong>Compliance Shield Active</strong>: Candidate name, email, phone, location, and social handles are masked to enforce unbiased, merit-based screening.
                </span>
              </div>
            )}

            {/* Social Accounts */}
            <div>
              <h3 className="text-[10px] font-bold text-slate-400 uppercase tracking-wider mb-2">Professional Profiles</h3>
              <div className="flex gap-2">
                {hasLinkedin && (
                  <a 
                    href={displayLinkedin} 
                    target="_blank" 
                    rel="noreferrer"
                    className={`px-3 py-1.5 rounded-lg text-xs font-semibold border text-center flex-1 transition-all ${
                      blindRecruitment 
                        ? "bg-slate-100 dark:bg-slate-800 border-border-light dark:border-border-dark text-slate-400 cursor-not-allowed" 
                        : "bg-indigo-50 dark:bg-indigo-950/20 border-indigo-100 dark:border-indigo-900/30 text-brand-600 dark:text-brand-400 hover:bg-indigo-100"
                    }`}
                  >
                    LinkedIn
                  </a>
                )}
                {hasGithub && (
                  <a 
                    href={displayGithub} 
                    target="_blank" 
                    rel="noreferrer"
                    className={`px-3 py-1.5 rounded-lg text-xs font-semibold border text-center flex-1 transition-all ${
                      blindRecruitment 
                        ? "bg-slate-100 dark:bg-slate-800 border-border-light dark:border-border-dark text-slate-400 cursor-not-allowed" 
                        : "bg-slate-100 dark:bg-slate-800 border-border-light dark:border-border-dark text-slate-700 dark:text-slate-300 hover:bg-slate-200"
                    }`}
                  >
                    GitHub
                  </a>
                )}
              </div>
            </div>

            {/* Structured Education */}
            <div>
              <h3 className="text-[10px] font-bold text-slate-400 uppercase tracking-wider mb-3">Education History</h3>
              <div className="space-y-3">
                {candidate.parsed_data?.education?.map((edu: any, i: number) => (
                  <div key={i} className="flex gap-2.5">
                    <BookOpen className="w-4 h-4 text-slate-400 shrink-0 mt-0.5" />
                    <div>
                      <h4 className="text-xs font-bold text-slate-800 dark:text-slate-200">{edu.degree}</h4>
                      <p className="text-[11px] text-slate-500 mt-0.5">{edu.university}</p>
                      <p className="text-[10px] text-slate-400 font-medium mt-0.5">
                        Graduated {edu.graduation_year || "N/A"} {edu.gpa ? `• GPA: ${edu.gpa}` : ""}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Extracted Skills Categorized */}
            <div>
              <h3 className="text-[10px] font-bold text-slate-400 uppercase tracking-wider mb-3">Skills Categorization</h3>
              <div className="space-y-3">
                {Object.entries(candidate.parsed_data?.skills || {}).map(([category, list]: [string, any]) => {
                  if (!list || list.length === 0) return null;
                  return (
                    <div key={category}>
                      <h4 className="text-[10px] font-bold text-slate-500 capitalize">{category.replace("_", " ")}</h4>
                      <div className="flex flex-wrap gap-1.5 mt-1.5">
                        {list.map((skill: string) => (
                          <span key={skill} className="px-2 py-0.5 rounded-md text-[10px] font-semibold bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 border border-slate-200/40 dark:border-slate-700/30">
                            {skill}
                          </span>
                        ))}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

          </div>

          {/* RIGHT PANEL: AI SCREENING REPORT */}
          <div className="flex-1 flex flex-col overflow-hidden">
            
            {/* TABS NAVIGATION */}
            <div className="px-8 border-b border-border-light dark:border-border-dark bg-slate-50/20 dark:bg-slate-900/20 flex gap-6">
              {[
                { id: "match", label: "Match Intelligence" },
                { id: "integrity", label: "Timeline & Stability" },
                { id: "interview", label: "AI Interview Prep" },
                { id: "optimize", label: "Optimization Hub" }
              ].map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id as any)}
                  className={`py-4 text-xs font-semibold tracking-wide border-b-2 transition-all duration-200 relative ${
                    activeTab === tab.id
                      ? "border-brand-600 text-brand-600 dark:text-brand-400 font-bold"
                      : "border-transparent text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200"
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>

            {/* TAB PANELS CONTAINER */}
            <div className="p-8 flex-1 overflow-y-auto space-y-6">
              
              {/* TAB 1: MATCH INTELLIGENCE */}
              {activeTab === "match" && (
                <div className="space-y-6 animate-in fade-in duration-300">
                  
                  {/* Circle Gauges */}
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                    <div className="p-5 rounded-2xl bg-slate-50 dark:bg-slate-800/40 border border-border-light dark:border-border-dark text-center">
                      <div className="text-[11px] font-bold text-slate-400 uppercase tracking-wider mb-2">ATS Score</div>
                      <div className="text-4xl font-black text-brand-600 dark:text-brand-400">{ats_score}%</div>
                      <p className="text-[10px] text-slate-400 mt-2">Overall profile structure alignment</p>
                    </div>
                    <div className="p-5 rounded-2xl bg-slate-50 dark:bg-slate-800/40 border border-border-light dark:border-border-dark text-center">
                      <div className="text-[11px] font-bold text-slate-400 uppercase tracking-wider mb-2">Semantic Job Fit</div>
                      <div className="text-4xl font-black text-indigo-600 dark:text-indigo-400">{fit_score}%</div>
                      <p className="text-[10px] text-slate-400 mt-2">Core tech skill overlap index</p>
                    </div>
                    <div className="p-5 rounded-2xl bg-slate-50 dark:bg-slate-800/40 border border-border-light dark:border-border-dark text-center">
                      <div className="text-[11px] font-bold text-slate-400 uppercase tracking-wider mb-2">AI Confidence</div>
                      <div className="text-4xl font-black text-emerald-600 dark:text-emerald-400">{confidence}%</div>
                      <p className="text-[10px] text-slate-400 mt-2">Parser precision trust factor</p>
                    </div>
                  </div>

                  {/* Sub-score Progress Bars */}
                  <div className="p-6 rounded-2xl border border-border-light dark:border-border-dark bg-white dark:bg-slate-900 shadow-sm space-y-4">
                    <h3 className="text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider">Fit Breakdown</h3>
                    <div className="space-y-3.5">
                      {[
                        { label: "Technical Skills Alignment", value: breakdown.skill_score, color: "bg-brand-500" },
                        { label: "Experience Relevance", value: breakdown.experience_score, color: "bg-indigo-500" },
                        { label: "Project Architecture Complexity", value: breakdown.project_score, color: "bg-violet-500" },
                        { label: "Education Mapping", value: breakdown.education_score, color: "bg-pink-500" },
                        { label: "Certifications Compliance", value: breakdown.certification_score, color: "bg-emerald-500" }
                      ].map((item) => (
                        <div key={item.label} className="space-y-1">
                          <div className="flex justify-between text-xs font-medium">
                            <span className="text-slate-600 dark:text-slate-400">{item.label}</span>
                            <span className="font-bold text-slate-800 dark:text-slate-200">{item.value}%</span>
                          </div>
                          <div className="w-full h-2 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
                            <div className={`h-full rounded-full ${item.color}`} style={{ width: `${item.value}%` }} />
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Natural Language Decision Summary */}
                  <div className="space-y-4">
                    <h3 className="text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider">Evaluation Highlights</h3>
                    <p className="text-sm text-slate-600 dark:text-slate-300 bg-slate-50 dark:bg-slate-950/25 p-4 rounded-2xl leading-relaxed">
                      {explanation.summary}
                    </p>
                    
                    {/* Strengths vs Gaps Split */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div className="p-5 rounded-2xl border border-emerald-500/10 bg-emerald-500/5 space-y-3">
                        <h4 className="text-xs font-bold text-emerald-700 dark:text-emerald-400 uppercase tracking-wide flex items-center gap-1.5">
                          <CheckCircle2 className="w-4 h-4 text-emerald-500" /> Key Strengths
                        </h4>
                        <ul className="space-y-2">
                          {explanation.strengths.map((str: string, idx: number) => (
                            <li key={idx} className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed pl-1.5 border-l border-emerald-500/20">
                              {str}
                            </li>
                          ))}
                        </ul>
                      </div>

                      <div className="p-5 rounded-2xl border border-red-500/10 bg-red-500/5 space-y-3">
                        <h4 className="text-xs font-bold text-red-700 dark:text-red-400 uppercase tracking-wide flex items-center gap-1.5">
                          <AlertTriangle className="w-4 h-4 text-red-500" /> Identified Gaps
                        </h4>
                        <ul className="space-y-2">
                          {explanation.gaps.map((gap: string, idx: number) => (
                            <li key={idx} className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed pl-1.5 border-l border-red-500/20">
                              {gap}
                            </li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  </div>

                </div>
              )}

              {/* TAB 2: TIMELINE & STABILITY */}
              {activeTab === "integrity" && (
                <div className="space-y-6 animate-in fade-in duration-300">
                  
                  {/* Stability score meter */}
                  <div className="p-6 rounded-2xl border border-border-light dark:border-border-dark bg-slate-50/40 dark:bg-slate-800/30 flex items-center gap-6">
                    <div className="w-20 h-20 rounded-full bg-gradient-to-tr from-brand-500 to-indigo-600 flex items-center justify-center text-white text-2xl font-black shadow-lg shadow-indigo-500/10">
                      {fraud_report.stability.score}%
                    </div>
                    <div>
                      <h3 className="text-sm font-bold text-slate-800 dark:text-slate-200">
                        Stability Index: <span className="text-brand-600 dark:text-brand-400">{fraud_report.stability.status}</span>
                      </h3>
                      <p className="text-xs text-slate-500 mt-1">
                        Average Tenure: <strong className="text-slate-700 dark:text-slate-300">{fraud_report.stability.average_tenure_months} months</strong> per role 
                        across {fraud_report.stability.total_companies} companies.
                      </p>
                    </div>
                  </div>

                  {/* Overlap & Fraud Alarms */}
                  <div className="space-y-4">
                    <h3 className="text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider">Integrity Audit</h3>
                    
                    {fraud_report.timeline_overlaps.length === 0 ? (
                      <div className="p-4 rounded-2xl bg-emerald-500/5 border border-emerald-500/10 text-xs text-emerald-600 dark:text-emerald-400 flex items-center gap-2">
                        <CheckCircle2 className="w-4.5 h-4.5 text-emerald-500" />
                        <span>Timeline Check Passed: No overlapping full-time employment dates detected in candidate history.</span>
                      </div>
                    ) : (
                      fraud_report.timeline_overlaps.map((over: any, idx: number) => (
                        <div key={idx} className="p-4 rounded-2xl bg-red-500/5 border border-red-500/10 text-xs text-red-600 dark:text-red-400 flex gap-2.5">
                          <ShieldAlert className="w-5 h-5 text-red-500 shrink-0 mt-0.5" />
                          <div>
                            <strong className="font-bold">Timeline Overlap Alert!</strong>
                            <p className="mt-1 leading-relaxed">
                              Detected concurrent employment at <strong>{over.role_1}</strong> and <strong>{over.role_2}</strong> lasting roughly {over.overlap_months} months.
                            </p>
                          </div>
                        </div>
                      ))
                    )}
                    
                    {/* Skill Inflation Alert */}
                    {fraud_report.skill_inflation.flagged && (
                      <div className="p-4 rounded-2xl bg-amber-500/5 border border-amber-500/10 text-xs text-amber-600 dark:text-amber-400 flex gap-2.5">
                        <AlertTriangle className="w-5 h-5 text-amber-500 shrink-0 mt-0.5" />
                        <div>
                          <strong className="font-bold">Potential Skill Inflation Alert</strong>
                          <p className="mt-1 leading-relaxed">{fraud_report.skill_inflation.reason}</p>
                        </div>
                      </div>
                    )}
                  </div>

                  {/* Employment Gaps */}
                  <div className="space-y-4">
                    <h3 className="text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider">Employment Gaps & Breaks</h3>
                    {fraud_report.employment_gaps.length === 0 ? (
                      <p className="text-xs text-slate-500">No notable employment gaps (greater than 3 months) were found in the career timeline.</p>
                    ) : (
                      <div className="space-y-3">
                        {fraud_report.employment_gaps.map((gap: any, idx: number) => (
                          <div key={idx} className="p-4 rounded-2xl border border-border-light dark:border-border-dark bg-white dark:bg-slate-900 flex gap-4">
                            <Calendar className="w-5 h-5 text-slate-400 shrink-0 mt-0.5" />
                            <div className="space-y-1">
                              <h4 className="text-xs font-bold text-slate-800 dark:text-slate-200">
                                Career Break ({gap.gap_months} months)
                              </h4>
                              <p className="text-[10px] text-slate-400 font-medium">
                                Timeline: Between '{gap.after_role}' and '{gap.before_role}'
                              </p>
                              <p className="text-xs text-slate-600 dark:text-slate-400 mt-1 leading-relaxed bg-slate-50 dark:bg-slate-950/25 p-2 rounded-lg">
                                <strong>AI Context:</strong> {gap.explanation}
                              </p>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>

                </div>
              )}

              {/* TAB 3: AI INTERVIEW PREP */}
              {activeTab === "interview" && (
                <div className="space-y-6 animate-in fade-in duration-300">
                  <div className="flex items-center justify-between">
                    <h3 className="text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider">Tailored Technical Questions</h3>
                    <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-brand-500/10 text-brand-600 dark:text-brand-400 flex items-center gap-1">
                      <Sparkles className="w-3 h-3" /> Synthesis Engine
                    </span>
                  </div>
                  
                  <div className="space-y-4">
                    {interview_questions.map((q: any, idx: number) => (
                      <div key={idx} className="p-5 rounded-2xl border border-border-light dark:border-border-dark bg-white dark:bg-slate-900 space-y-3 shadow-sm hover:border-brand-500/30 transition-all duration-200">
                        <div className="flex items-center justify-between">
                          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Question {idx + 1}</span>
                          <span className="text-[10px] font-bold text-brand-600 dark:text-brand-400 bg-brand-500/5 px-2 py-0.5 rounded-md border border-brand-500/10">{q.topic}</span>
                        </div>
                        <p className="text-sm font-semibold text-slate-900 dark:text-white leading-relaxed">
                          {q.question}
                        </p>
                        <div className="p-3.5 bg-slate-50 dark:bg-slate-950/30 rounded-xl space-y-1 border border-slate-150/40 dark:border-slate-800/30">
                          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider flex items-center gap-1">
                            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500" /> Scoring Rubric & Ideal Answer
                          </span>
                          <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
                            {q.ideal_answer_guideline}
                          </p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* TAB 4: OPTIMIZATION HUB */}
              {activeTab === "optimize" && (
                <div className="space-y-6 animate-in fade-in duration-300">
                  
                  {/* Prioritized Keywords */}
                  <div className="p-5 rounded-2xl border border-border-light dark:border-border-dark bg-white dark:bg-slate-900 space-y-3 shadow-sm">
                    <h3 className="text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider">Missing Required Keywords</h3>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <div className="space-y-1.5">
                        <span className="text-[10px] font-bold text-red-500 uppercase tracking-wider">High Priority</span>
                        <div className="flex flex-wrap gap-1.5">
                          {improvement_suggestions.keyword_suggestions.high_priority.length === 0 ? (
                            <span className="text-xs text-slate-400 italic">None - All critical skills matched</span>
                          ) : (
                            improvement_suggestions.keyword_suggestions.high_priority.map((kw: string) => (
                              <span key={kw} className="px-2.5 py-1 rounded-lg text-xs font-bold bg-red-500/10 text-red-600 dark:text-red-400 border border-red-500/20">
                                + {kw}
                              </span>
                            ))
                          )}
                        </div>
                      </div>
                      <div className="space-y-1.5">
                        <span className="text-[10px] font-bold text-amber-500 uppercase tracking-wider">Medium Priority</span>
                        <div className="flex flex-wrap gap-1.5">
                          {improvement_suggestions.keyword_suggestions.medium_priority.length === 0 ? (
                            <span className="text-xs text-slate-400 italic">None - High overlap</span>
                          ) : (
                            improvement_suggestions.keyword_suggestions.medium_priority.map((kw: string) => (
                              <span key={kw} className="px-2.5 py-1 rounded-lg text-xs font-bold bg-amber-500/10 text-amber-600 dark:text-amber-400 border border-amber-500/20">
                                + {kw}
                              </span>
                            ))
                          )}
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* STAR Bullet Point Rewrites */}
                  <div className="space-y-4">
                    <h3 className="text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider">STAR Bullet Point Rewrites</h3>
                    <div className="space-y-4">
                      {improvement_suggestions.bullet_rewrites.map((rw: any, idx: number) => (
                        <div key={idx} className="border border-border-light dark:border-border-dark rounded-2xl overflow-hidden shadow-sm">
                          <div className="px-4 py-2 bg-slate-50 dark:bg-slate-950/20 border-b border-border-light dark:border-border-dark flex justify-between text-[10px] font-bold text-slate-400">
                            <span>REWRITE SUGGESTION {idx + 1}</span>
                            <span className="text-brand-600 dark:text-brand-400">STAR STRUCTURED</span>
                          </div>
                          <div className="p-5 grid grid-cols-1 md:grid-cols-2 gap-4 bg-white dark:bg-slate-900">
                            <div className="space-y-1.5">
                              <span className="text-[10px] font-bold text-red-500 uppercase tracking-wider">Before (Weak Bullet)</span>
                              <p className="text-xs text-slate-500 line-through leading-relaxed bg-red-500/5 p-3 rounded-xl border border-red-500/10">
                                "{rw.original}"
                              </p>
                            </div>
                            <div className="space-y-1.5">
                              <span className="text-[10px] font-bold text-emerald-500 uppercase tracking-wider">After (AI Optimized)</span>
                              <p className="text-xs text-slate-800 dark:text-slate-200 font-medium leading-relaxed bg-emerald-500/5 p-3 rounded-xl border border-emerald-500/10">
                                "{rw.improved}"
                              </p>
                            </div>
                          </div>
                          <div className="px-5 py-3 bg-slate-50/50 dark:bg-slate-950/10 border-t border-border-light dark:border-border-dark text-[11px] text-slate-500 leading-relaxed">
                            <strong>AI Rationale:</strong> {rw.rationale}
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

      </div>
      
    </div>
  );
}
