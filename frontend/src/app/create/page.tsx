"use client";

import { useState, useCallback } from "react";
import { api, Project, Task } from "@/lib/api";
import { GENRES } from "@/lib/constants";
import { StylePad } from "@/components/StylePad";
import { TaskProgress } from "@/components/TaskProgress";
import { WaveformPlayer } from "@/components/WaveformPlayer";
import { StepIndicator } from "@/components/StepIndicator";
import { useTaskPolling } from "@/hooks/useTaskPolling";

type Step = "setup" | "lyrics" | "generate" | "finalize";

const CREATE_STEPS = [
  { id: "setup", label: "Setup" },
  { id: "lyrics", label: "Lyrics" },
  { id: "generate", label: "Generate" },
  { id: "finalize", label: "Finalize" },
];

const LANGUAGES = [
  { value: "zh", label: "Chinese" },
  { value: "en", label: "English" },
  { value: "es", label: "Spanish" },
  { value: "ja", label: "Japanese" },
  { value: "ko", label: "Korean" },
  { value: "fr", label: "French" },
  { value: "de", label: "German" },
  { value: "pt", label: "Portuguese" },
];

export default function CreatePage() {
  const [step, setStep] = useState<Step>("setup");
  const [maxReached, setMaxReached] = useState<Step>("setup");
  const [project, setProject] = useState<Project | null>(null);
  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");

  const [form, setForm] = useState({
    title: "",
    genre: "pop",
    bpm: 120,
    description: "",
    theme: "",
    mood: "",
    language: "zh",
  });
  const [style, setStyle] = useState({ x: 0.5, y: 0.5 });

  // Per-segment generation state
  const [genStates, setGenStates] = useState<
    Record<string, { taskId: string | null; task: Task | null }>
  >({});

  const [lyricsTaskId, setLyricsTaskId] = useState<string | null>(null);
  const [stitchTaskId, setStitchTaskId] = useState<string | null>(null);
  const { task: lyricsTask } = useTaskPolling(lyricsTaskId);
  const { task: stitchTask } = useTaskPolling(stitchTaskId);

  const goToStep = (s: Step) => {
    setStep(s);
    const order: Step[] = ["setup", "lyrics", "generate", "finalize"];
    if (order.indexOf(s) > order.indexOf(maxReached)) setMaxReached(s);
  };

  const refreshProject = useCallback(async (id: string) => {
    const p = await api.getProject(id);
    setProject(p);
    return p;
  }, []);

  /* ── Step 1: Create project ─────────────────────────── */
  const handleCreateProject = async () => {
    setErrorMessage("");
    setLoading(true);
    try {
      const p = await api.createProject({
        title: form.title || "Untitled Song",
        genre: form.genre,
        bpm: form.bpm,
        description: form.description,
      });
      setProject(p);
      goToStep("lyrics");
    } catch (e: any) {
      setErrorMessage(e?.message || "Failed to create project");
    } finally {
      setLoading(false);
    }
  };

  /* ── Step 2: Generate lyrics ────────────────────────── */
  const handleGenerateLyrics = async () => {
    if (!project) return;
    setErrorMessage("");
    setLoading(true);
    try {
      const { task_id } = await api.generateLyrics({
        project_id: project.id,
        theme: form.theme,
        mood: form.mood,
        language: form.language,
      });
      setLyricsTaskId(task_id);
    } catch (e: any) {
      setErrorMessage(e?.message || "Failed to start lyrics generation");
    } finally {
      setLoading(false);
    }
  };

  // Auto-refresh after lyrics complete
  if (lyricsTask?.status === "completed" && project && lyricsTaskId) {
    refreshProject(project.id).then(() => setLyricsTaskId(null));
  }

  /* ── Step 3: Per-segment audio generation ───────────── */
  const handleGenerateSegment = async (segmentId: string) => {
    setErrorMessage("");
    try {
      const t = await api.generateSegment(segmentId, { duration_sec: 15 });
      setGenStates((prev) => ({
        ...prev,
        [segmentId]: { taskId: t.id, task: t },
      }));

      const poll = setInterval(async () => {
        try {
          const updated = await api.getTask(t.id);
          setGenStates((prev) => ({
            ...prev,
            [segmentId]: { taskId: t.id, task: updated },
          }));
          if (updated.status === "completed" || updated.status === "failed") {
            clearInterval(poll);
            if (updated.status === "completed" && project) {
              refreshProject(project.id);
            }
          }
        } catch {
          clearInterval(poll);
        }
      }, 2000);
    } catch (e: any) {
      setErrorMessage(e?.message || "Failed to generate segment audio");
    }
  };

  /* ── Step 4: Stitch & master ────────────────────────── */
  const handleStitch = async () => {
    if (!project) return;
    setErrorMessage("");
    setLoading(true);
    try {
      const { task_id } = await api.stitchProject(project.id);
      setStitchTaskId(task_id);
    } catch (e: any) {
      setErrorMessage(e?.message || "Failed to stitch project");
    } finally {
      setLoading(false);
    }
  };

  const typeBadge = (type: string) => {
    const colors: Record<string, string> = {
      verse: "bg-blue-500/15 text-blue-400",
      chorus: "bg-primary/15 text-primary",
      bridge: "bg-accent/15 text-accent",
      intro: "bg-green-500/15 text-green-400",
      outro: "bg-amber-500/15 text-amber-400",
      pre_chorus: "bg-violet-500/15 text-violet-400",
    };
    return colors[type] ?? "bg-surface-hover text-text-secondary";
  };

  return (
    <div className="mx-auto max-w-4xl space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-text-primary">Create a New Song</h1>
        <p className="mt-1 text-text-secondary">AI-powered song creation in four steps.</p>
      </div>

      <StepIndicator
        steps={CREATE_STEPS}
        current={step}
        reached={maxReached}
        onStepClick={(s) => goToStep(s as Step)}
      />

      {errorMessage && (
        <div className="rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-2 text-sm text-red-300">
          {errorMessage}
        </div>
      )}

      {/* ── Setup ── */}
      {step === "setup" && (
        <div className="space-y-5">
          <div>
            <label className="mb-1 block text-sm text-text-secondary">Song Title</label>
            <input
              value={form.title}
              onChange={(e) => setForm({ ...form, title: e.target.value })}
              placeholder="My New Song"
              className="w-full rounded-lg border border-border bg-surface px-4 py-2 text-text-primary placeholder:text-muted focus:border-primary focus:outline-none"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="mb-1 block text-sm text-text-secondary">Genre</label>
              <select
                value={form.genre}
                onChange={(e) => setForm({ ...form, genre: e.target.value })}
                className="w-full rounded-lg border border-border bg-surface px-4 py-2 text-text-primary focus:border-primary focus:outline-none"
              >
                {GENRES.map((g) => (
                  <option key={g} value={g}>{g}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="mb-1 block text-sm text-text-secondary">Language</label>
              <select
                value={form.language}
                onChange={(e) => setForm({ ...form, language: e.target.value })}
                className="w-full rounded-lg border border-border bg-surface px-4 py-2 text-text-primary focus:border-primary focus:outline-none"
              >
                {LANGUAGES.map((l) => (
                  <option key={l.value} value={l.value}>{l.label}</option>
                ))}
              </select>
            </div>
          </div>

          <div>
            <label className="mb-1 block text-sm text-text-secondary">BPM: {form.bpm}</label>
            <input
              type="range"
              min={60}
              max={200}
              value={form.bpm}
              onChange={(e) => setForm({ ...form, bpm: +e.target.value })}
              className="w-full accent-primary"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="mb-1 block text-sm text-text-secondary">Theme / Description</label>
              <textarea
                value={form.theme}
                onChange={(e) => setForm({ ...form, theme: e.target.value })}
                placeholder="A melancholic ballad about lost love under city lights..."
                rows={3}
                className="w-full rounded-lg border border-border bg-surface px-4 py-2 text-text-primary placeholder:text-muted focus:border-primary focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1 block text-sm text-text-secondary">Mood</label>
              <StylePad value={style} onChange={setStyle} />
            </div>
          </div>

          <button
            onClick={handleCreateProject}
            disabled={loading}
            className="w-full rounded-lg bg-primary py-3 font-medium text-white transition hover:bg-primary-hover disabled:opacity-50"
          >
            {loading ? "Creating..." : "Create Project"}
          </button>
        </div>
      )}

      {/* ── Lyrics ── */}
      {step === "lyrics" && project && (
        <div className="space-y-4">
          {!lyricsTaskId && project.segments.length === 0 && (
            <button
              onClick={handleGenerateLyrics}
              disabled={loading}
              className="w-full rounded-lg bg-primary py-3 font-medium text-white transition hover:bg-primary-hover disabled:opacity-50"
            >
              {loading ? "Starting..." : "Generate Lyrics with AI"}
            </button>
          )}

          {lyricsTaskId && (
            <TaskProgress task={lyricsTask} isPolling={!!lyricsTaskId} />
          )}

          {project.segments.length > 0 && (
            <div className="space-y-3">
              {project.segments.map((seg) => (
                <div
                  key={seg.id}
                  className="rounded-xl border border-border bg-surface p-4"
                >
                  <div className="mb-2 flex items-center gap-2">
                    <span
                      className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${typeBadge(seg.type)}`}
                    >
                      {seg.type.replace("_", " ")}
                    </span>
                    <span className="text-xs text-muted">#{seg.order + 1}</span>
                  </div>
                  <pre className="whitespace-pre-wrap text-sm text-text-primary">
                    {seg.lyrics}
                  </pre>
                </div>
              ))}

              <button
                onClick={() => goToStep("generate")}
                className="w-full rounded-lg bg-primary py-3 font-medium text-white transition hover:bg-primary-hover"
              >
                Continue to Generate
              </button>
            </div>
          )}
        </div>
      )}

      {/* ── Generate audio per segment ── */}
      {step === "generate" && project && (
        <div className="space-y-4">
          <p className="text-sm text-text-secondary">
            Generate audio for each segment. You can regenerate for different versions, then select your favorite.
          </p>

          {project.segments.map((seg) => {
            const gs = genStates[seg.id];
            return (
              <div
                key={seg.id}
                className="space-y-3 rounded-xl border border-border bg-surface p-4"
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span
                      className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${typeBadge(seg.type)}`}
                    >
                      {seg.type.replace("_", " ")}
                    </span>
                    <span className="text-sm text-text-primary">#{seg.order + 1}</span>
                    {seg.selected_version_id && (
                      <span className="rounded-full bg-green-500/15 px-2 py-0.5 text-xs text-green-400">
                        Selected
                      </span>
                    )}
                  </div>
                  <button
                    onClick={() => handleGenerateSegment(seg.id)}
                    disabled={gs?.task?.status === "processing"}
                    className="rounded-lg bg-accent/15 px-4 py-1.5 text-sm font-medium text-accent transition hover:bg-accent/25 disabled:opacity-50"
                  >
                    {gs?.task?.status === "processing" ? "Generating..." : "Generate"}
                  </button>
                </div>

                {gs?.task && (
                  <TaskProgress
                    task={gs.task}
                    isPolling={gs.task.status === "processing"}
                  />
                )}

                {seg.versions.length > 0 && (
                  <div className="space-y-2">
                    {seg.versions.map((v, vi) => (
                      <div key={v.id} className="space-y-1">
                        <div className="flex items-center justify-between">
                          <span className="text-xs text-muted">Version {vi + 1}</span>
                          <button
                            onClick={() =>
                              api
                                .selectVersion(seg.id, v.id)
                                .then(() => refreshProject(project.id))
                            }
                            className={`rounded px-3 py-1 text-xs font-medium transition ${
                              seg.selected_version_id === v.id
                                ? "bg-green-500/15 text-green-400"
                                : "bg-surface-hover text-text-secondary hover:text-text-primary"
                            }`}
                          >
                            {seg.selected_version_id === v.id ? "Selected" : "Select"}
                          </button>
                        </div>
                        <WaveformPlayer
                          audioUrl={`/files/${v.audio_path}`}
                          height={48}
                        />
                      </div>
                    ))}
                  </div>
                )}
              </div>
            );
          })}

          <button
            onClick={() => goToStep("finalize")}
            className="w-full rounded-lg bg-primary py-3 font-medium text-white transition hover:bg-primary-hover"
          >
            Finalize Song
          </button>
        </div>
      )}

      {/* ── Stitch & Master ── */}
      {step === "finalize" && project && (
        <div className="space-y-4">
          <button
            onClick={handleStitch}
            disabled={loading || stitchTask?.status === "processing"}
            className="w-full rounded-lg bg-accent py-3 font-medium text-white transition hover:opacity-90 disabled:opacity-50"
          >
            {loading ? "Starting..." : "Stitch & Master Final Song"}
          </button>

          {stitchTaskId && (
            <TaskProgress task={stitchTask} isPolling={!!stitchTaskId} />
          )}

          {stitchTask?.status === "completed" && stitchTask.result_filename && (
            <div className="space-y-3">
              <h3 className="font-semibold text-text-primary">Your Song is Ready!</h3>
              <WaveformPlayer audioUrl={`/files/${stitchTask.result_filename}`} />
            </div>
          )}
        </div>
      )}
    </div>
  );
}
