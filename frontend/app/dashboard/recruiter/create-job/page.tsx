"use client";

import React, { useState } from "react";
import DashboardShell from "../../../components/DashboardShell";
import { useRouter } from "next/navigation";
import { useUserStore } from "../../../store/store";
import { ArrowLeft, Save, Briefcase, Plus, AlertCircle } from "lucide-react";

export default function CreateJob() {
  const { token } = useUserStore();
  const router = useRouter();
  
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [requiredSkillsStr, setRequiredSkillsStr] = useState("");
  const [preferredSkillsStr, setPreferredSkillsStr] = useState("");
  const [expMin, setExpMin] = useState(0);
  const [expMax, setExpMax] = useState(5);
  const [education, setEducation] = useState("BS");
  
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setSuccess(false);

    // Parse comma-separated skills into arrays of clean strings
    const required_skills = requiredSkillsStr
      .split(",")
      .map(s => s.trim())
      .filter(s => s.length > 0);
      
    const preferred_skills = preferredSkillsStr
      .split(",")
      .map(s => s.trim())
      .filter(s => s.length > 0);

    if (required_skills.length === 0) {
      setError("Please specify at least one required skill.");
      setLoading(false);
      return;
    }

    try {
      const response = await fetch("http://localhost:8000/api/v1/jobs", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          title,
          description,
          required_skills,
          preferred_skills,
          experience_min: expMin,
          experience_max: expMax,
          education_required: education
        })
      });

      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.detail || "Failed to create job opening.");
      }

      setSuccess(true);
      setTimeout(() => {
        router.push("/dashboard/recruiter");
      }, 1500);

    } catch (err: any) {
      setError(err.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <DashboardShell>
      <div className="max-w-3xl mx-auto space-y-8 animate-in fade-in duration-300">
        
        {/* BACK ACTION */}
        <button
          onClick={() => router.push("/dashboard/recruiter")}
          className="flex items-center gap-2 text-xs font-semibold text-slate-500 hover:text-slate-800 dark:hover:text-slate-200 transition-colors"
        >
          <ArrowLeft className="w-4 h-4" /> Cancel and back to workspace
        </button>

        {/* WIZARD CARD */}
        <div className="bg-white dark:bg-slate-900 rounded-3xl border border-border-light dark:border-border-dark p-8 shadow-sm space-y-6">
          
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-indigo-500/10 text-brand-600 dark:text-brand-400 flex items-center justify-center border border-brand-500/15">
              <Briefcase className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-slate-900 dark:text-white">Post New Job Requirement</h2>
              <p className="text-xs text-slate-400 mt-0.5">Define core skills, experience range, and role expectations.</p>
            </div>
          </div>

          {error && (
            <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-xs text-red-400 font-semibold text-center flex items-center justify-center gap-2">
              <AlertCircle className="w-4.5 h-4.5 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          {success && (
            <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-xs text-emerald-600 dark:text-emerald-400 font-bold text-center">
              Job created successfully! Generating semantic vectors and redirecting...
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-6">
            
            {/* Title */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Job Title</label>
              <input
                type="text"
                required
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="Senior Full-Stack Engineer"
                className="w-full px-4 py-3 rounded-xl border border-border-light dark:border-border-dark bg-slate-50 dark:bg-slate-950 text-xs text-slate-900 dark:text-slate-100 focus:outline-none focus:border-brand-500 transition-all"
              />
            </div>

            {/* Description */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Job Description</label>
              <textarea
                required
                rows={6}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Paste the full job specification here. The semantic AI engine will parse this description to extract context beyond simple keywords..."
                className="w-full px-4 py-3 rounded-xl border border-border-light dark:border-border-dark bg-slate-50 dark:bg-slate-950 text-xs text-slate-900 dark:text-slate-100 focus:outline-none focus:border-brand-500 transition-all resize-none leading-relaxed"
              />
            </div>

            {/* Grid for parameters */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              
              <div className="space-y-1.5">
                <label className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Min Experience (Years)</label>
                <input
                  type="number"
                  min={0}
                  required
                  value={expMin}
                  onChange={(e) => setExpMin(parseInt(e.target.value) || 0)}
                  className="w-full px-4 py-3 rounded-xl border border-border-light dark:border-border-dark bg-slate-50 dark:bg-slate-950 text-xs text-slate-900 dark:text-slate-100 focus:outline-none focus:border-brand-500 transition-all"
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Max Experience (Years)</label>
                <input
                  type="number"
                  min={0}
                  required
                  value={expMax}
                  onChange={(e) => setExpMax(parseInt(e.target.value) || 0)}
                  className="w-full px-4 py-3 rounded-xl border border-border-light dark:border-border-dark bg-slate-50 dark:bg-slate-950 text-xs text-slate-900 dark:text-slate-100 focus:outline-none focus:border-brand-500 transition-all"
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Required Education</label>
                <select
                  value={education}
                  onChange={(e) => setEducation(e.target.value)}
                  className="w-full px-4 py-3 rounded-xl border border-border-light dark:border-border-dark bg-slate-50 dark:bg-slate-950 text-xs text-slate-900 dark:text-slate-100 focus:outline-none focus:border-brand-500 transition-all"
                >
                  <option value="High School">High School / Diploma</option>
                  <option value="BS">Bachelor's Degree (BS / BTech)</option>
                  <option value="MS">Master's Degree (MS / MTech / MBA)</option>
                  <option value="PhD">Doctorate Degree (PhD)</option>
                </select>
              </div>

            </div>

            {/* Required Skills Comma Separated */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Required Technical Skills (Comma Separated)</label>
              <input
                type="text"
                required
                value={requiredSkillsStr}
                onChange={(e) => setRequiredSkillsStr(e.target.value)}
                placeholder="React, Next.js, Node.js, TypeScript, PostgreSQL"
                className="w-full px-4 py-3 rounded-xl border border-border-light dark:border-border-dark bg-slate-50 dark:bg-slate-950 text-xs text-slate-900 dark:text-slate-100 focus:outline-none focus:border-brand-500 transition-all"
              />
              <p className="text-[10px] text-slate-400">Specify core technical competencies. The parser matches them semantically (e.g. PyTorch overlaps with Deep Learning).</p>
            </div>

            {/* Preferred Skills Comma Separated */}
            <div className="space-y-1.5">
              <label className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Preferred Skills & Certifications (Comma Separated)</label>
              <input
                type="text"
                value={preferredSkillsStr}
                onChange={(e) => setPreferredSkillsStr(e.target.value)}
                placeholder="Docker, AWS Certified Solutions Architect, Kubernetes, Redis"
                className="w-full px-4 py-3 rounded-xl border border-border-light dark:border-border-dark bg-slate-50 dark:bg-slate-950 text-xs text-slate-900 dark:text-slate-100 focus:outline-none focus:border-brand-500 transition-all"
              />
              <p className="text-[10px] text-slate-400">Bonus attributes or certifications that boost candidate relevance scores.</p>
            </div>

            {/* Submit */}
            <button
              type="submit"
              disabled={loading || success}
              className="w-full py-4 rounded-xl text-xs font-bold bg-brand-600 hover:bg-brand-700 text-white shadow-lg shadow-indigo-500/10 hover:shadow-indigo-500/20 transition-all flex items-center justify-center gap-2 mt-4"
            >
              {loading ? "Saving requirement..." : "Publish Job Opening"}
              <Save className="w-4.5 h-4.5" />
            </button>

          </form>

        </div>

      </div>
    </DashboardShell>
  );
}
