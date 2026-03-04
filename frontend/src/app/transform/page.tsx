"use client";

import { useEffect, useState } from "react";
import { api, VoiceModel } from "@/lib/api";
import { STYLE_PRESETS } from "@/lib/constants";
import { AudioUploader } from "@/components/AudioUploader";
import { TaskProgress } from "@/components/TaskProgress";
import { WaveformPlayer } from "@/components/WaveformPlayer";
import { StepIndicator } from "@/components/StepIndicator";
import { useTaskPolling } from "@/hooks/useTaskPolling";

type Step = "upload" | "separate" | "modify" | "export";
type ModifyMode = "voice" | "style";

const TRANSFORM_STEPS = [
  { id: "upload", label: "Upload" },
  { id: "separate", label: "Separate" },
  { id: "modify", label: "Modify" },
  { id: "export", label: "Export" },
];

export default function TransformPage() {
  const [step, setStep] = useState<Step>("upload");
  const [maxReached, setMaxReached] = useState<Step>("upload");
  const [mode, setMode] = useState<ModifyMode>("voice");

  const goToStep = (s: Step) => {
    setStep(s);
    const order: Step[] = ["upload", "separate", "modify", "export"];
    if (order.indexOf(s) > order.indexOf(maxReached)) {
      setMaxReached(s);
    }
  };

  const [uploadTaskId, setUploadTaskId] = useState<string | null>(null);
  const [separateTaskId, setSeparateTaskId] = useState<string | null>(null);
  const [modifyTaskId, setModifyTaskId] = useState<string | null>(null);
  const [remixTaskId, setRemixTaskId] = useState<string | null>(null);

  const { task: uploadTask } = useTaskPolling(uploadTaskId);
  const { task: separateTask } = useTaskPolling(separateTaskId);
  const { task: modifyTask } = useTaskPolling(modifyTaskId);
  const { task: remixTask } = useTaskPolling(remixTaskId);

  const [voiceModels, setVoiceModels] = useState<VoiceModel[]>([]);
  const [selectedVoiceModel, setSelectedVoiceModel] = useState("");
  const [transpose, setTranspose] = useState(0);
  const [selectedStyle, setSelectedStyle] = useState("");

  useEffect(() => {
    api.listVoiceModels().then(setVoiceModels).catch(() => {});
  }, []);

  const handleUpload = async (file: File) => {
    const { task_id } = await api.uploadAndAnalyze(file);
    setUploadTaskId(task_id);
  };

  const handleSeparate = async () => {
    if (!uploadTaskId) return;
    const { task_id } = await api.separateAudio(uploadTaskId);
    setSeparateTaskId(task_id);
  };

  const handleConvertVoice = async () => {
    const stems = separateTask?.input_params?.stems as Record<string, string> | undefined;
    if (!stems?.vocals || !selectedVoiceModel) return;
    const { task_id } = await api.convertVoice({
      audio_path: stems.vocals,
      voice_model_id: selectedVoiceModel,
      transpose,
    });
    setModifyTaskId(task_id);
  };

  const handleRestyle = async () => {
    const stems = separateTask?.input_params?.stems as Record<string, string> | undefined;
    if (!stems?.no_vocals || !selectedStyle) return;
    const { task_id } = await api.restyleAudio({
      audio_path: stems.no_vocals,
      target_style: selectedStyle,
    });
    setModifyTaskId(task_id);
  };

  const analysis = uploadTask?.input_params?.analysis as Record<string, any> | undefined;
  const stems = separateTask?.input_params?.stems as Record<string, string> | undefined;

  const handleRemix = async () => {
    if (!modifyTask?.result_filename || !stems?.no_vocals) return;
    const { task_id } = await api.remixAudio({
      vocals_path: modifyTask.result_filename,
      accompaniment_path: stems.no_vocals,
    });
    setRemixTaskId(task_id);
  };

  return (
    <div className="mx-auto max-w-4xl space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-text-primary">Transform Existing Music</h1>
        <p className="mt-1 text-text-secondary">Upload, separate, modify, and export.</p>
      </div>

      <StepIndicator
        steps={TRANSFORM_STEPS}
        current={step}
        reached={maxReached}
        onStepClick={(s) => goToStep(s as Step)}
        accentColor="accent"
      />

      {/* Step 1: Upload */}
      {step === "upload" && (
        <div className="space-y-4">
          <AudioUploader onFileSelected={handleUpload} />

          {uploadTaskId && <TaskProgress task={uploadTask} isPolling={!!uploadTaskId} />}

          {uploadTask?.status === "completed" && analysis && (
            <div className="rounded-lg border border-border bg-surface p-4">
              <h3 className="mb-2 font-semibold">Analysis Results</h3>
              <div className="grid grid-cols-3 gap-4 text-sm">
                <div>
                  <span className="text-text-secondary">BPM:</span>{" "}
                  <span className="font-mono">{analysis.bpm || "N/A"}</span>
                </div>
                <div>
                  <span className="text-text-secondary">Key:</span>{" "}
                  <span className="font-mono">{analysis.key || "N/A"}</span>
                </div>
                <div>
                  <span className="text-text-secondary">Duration:</span>{" "}
                  <span className="font-mono">{analysis.duration_sec?.toFixed(1)}s</span>
                </div>
              </div>
              <button
                onClick={() => { setStep("separate"); handleSeparate(); }}
                className="mt-4 w-full rounded-lg bg-accent py-2.5 font-medium text-white hover:opacity-90"
              >
                Separate Stems
              </button>
            </div>
          )}
        </div>
      )}

      {/* Step 2: Separate */}
      {step === "separate" && (
        <div className="space-y-4">
          {separateTaskId && <TaskProgress task={separateTask} isPolling={!!separateTaskId} />}

          {separateTask?.status === "completed" && (
            <div className="space-y-3">
              <div className="rounded-lg border border-border bg-surface p-4">
                <h3 className="mb-2 font-semibold">Vocals</h3>
                <WaveformPlayer
                  audioUrl={`/files/${(separateTask.input_params?.stems as any)?.vocals}`}
                  height={60}
                />
              </div>
              <div className="rounded-lg border border-border bg-surface p-4">
                <h3 className="mb-2 font-semibold">Accompaniment</h3>
                <WaveformPlayer
                  audioUrl={`/files/${(separateTask.input_params?.stems as any)?.no_vocals}`}
                  height={60}
                />
              </div>
              <button
                onClick={() => setStep("modify")}
                className="w-full rounded-lg bg-accent py-2.5 font-medium text-white hover:opacity-90"
              >
                Continue to Modify
              </button>
            </div>
          )}
        </div>
      )}

      {/* Step 3: Modify */}
      {step === "modify" && (
        <div className="space-y-4">
          <div className="flex gap-2">
            <button
              onClick={() => setMode("voice")}
              className={`flex-1 rounded-lg py-2 text-sm font-medium ${
                mode === "voice" ? "bg-accent text-white" : "bg-surface text-text-secondary"
              }`}
            >
              Change Voice
            </button>
            <button
              onClick={() => setMode("style")}
              className={`flex-1 rounded-lg py-2 text-sm font-medium ${
                mode === "style" ? "bg-accent text-white" : "bg-surface text-text-secondary"
              }`}
            >
              Change Style
            </button>
          </div>

          {mode === "voice" && (
            <div className="space-y-3 rounded-lg border border-border bg-surface p-4">
              <label className="text-sm text-text-secondary">Voice Model</label>
              <select
                value={selectedVoiceModel}
                onChange={(e) => setSelectedVoiceModel(e.target.value)}
                className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm"
              >
                <option value="">Select a voice model...</option>
                {voiceModels.map((m) => (
                  <option key={m.id} value={m.id}>{m.name}</option>
                ))}
              </select>

              <label className="text-sm text-text-secondary">Transpose: {transpose} semitones</label>
              <input
                type="range" min={-12} max={12} value={transpose}
                onChange={(e) => setTranspose(+e.target.value)}
                className="w-full"
              />

              <label className="flex items-center gap-2 text-xs text-text-secondary">
                <input type="checkbox" required />
                I confirm I have rights to use this voice model
              </label>

              <button
                onClick={handleConvertVoice}
                disabled={!selectedVoiceModel}
                className="w-full rounded-lg bg-accent py-2.5 font-medium text-white hover:opacity-90 disabled:opacity-50"
              >
                Convert Voice
              </button>
            </div>
          )}

          {mode === "style" && (
            <div className="space-y-3">
              <div className="grid grid-cols-3 gap-3">
                {STYLE_PRESETS.map((s) => (
                  <button
                    key={s.id}
                    onClick={() => setSelectedStyle(s.id)}
                    className={`rounded-lg border p-3 text-left transition-colors ${
                      selectedStyle === s.id
                        ? "border-accent bg-accent/10"
                        : "border-border bg-surface hover:bg-surface-hover"
                    }`}
                  >
                    <div className="text-sm font-medium">{s.name}</div>
                    <div className="text-xs text-text-secondary">{s.description}</div>
                  </button>
                ))}
              </div>
              <button
                onClick={handleRestyle}
                disabled={!selectedStyle}
                className="w-full rounded-lg bg-accent py-2.5 font-medium text-white hover:opacity-90 disabled:opacity-50"
              >
                Restyle Accompaniment
              </button>
            </div>
          )}

          {modifyTaskId && <TaskProgress task={modifyTask} isPolling={!!modifyTaskId} />}

          {modifyTask?.status === "completed" && modifyTask.result_filename && (
            <div>
              <h3 className="mb-2 font-semibold">Modified Result</h3>
              <WaveformPlayer audioUrl={`/files/${modifyTask.result_filename}`} />
              <button
                onClick={() => setStep("export")}
                className="mt-3 w-full rounded-lg bg-accent py-2.5 font-medium text-white hover:opacity-90"
              >
                Continue to Export / Mixdown
              </button>
            </div>
          )}
        </div>
      )}

      {/* Step 4: Export */}
      {step === "export" && (
        <div className="space-y-4">
          {mode === "voice" ? (
            <div className="space-y-3">
              {!remixTaskId && (
                <button
                  onClick={handleRemix}
                  disabled={!modifyTask?.result_filename || !stems?.no_vocals}
                  className="w-full rounded-lg bg-accent py-2.5 font-medium text-white hover:opacity-90 disabled:opacity-50"
                >
                  Remix Converted Vocals with Accompaniment
                </button>
              )}

              {remixTaskId && <TaskProgress task={remixTask} isPolling={!!remixTaskId} />}

              {remixTask?.status === "completed" && remixTask.result_filename && (
                <div>
                  <h3 className="mb-2 font-semibold">Final Remixed Result</h3>
                  <WaveformPlayer audioUrl={`/files/${remixTask.result_filename}`} />
                  <a
                    href={`/api/tasks/${remixTaskId}/download`}
                    download
                    className="mt-3 block w-full rounded-lg bg-green-600 py-2.5 text-center font-medium text-white hover:bg-green-500"
                  >
                    Download
                  </a>
                </div>
              )}
            </div>
          ) : (
            modifyTask?.result_filename && (
              <div>
                <h3 className="mb-2 font-semibold">Final Result</h3>
                <WaveformPlayer audioUrl={`/files/${modifyTask.result_filename}`} />
                <a
                  href={`/api/tasks/${modifyTaskId}/download`}
                  download
                  className="mt-3 block w-full rounded-lg bg-green-600 py-2.5 text-center font-medium text-white hover:bg-green-500"
                >
                  Download
                </a>
              </div>
            )
          )}
        </div>
      )}
    </div>
  );
}
