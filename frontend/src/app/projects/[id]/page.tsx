"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { api, Project } from "@/lib/api";
import { WaveformPlayer } from "@/components/WaveformPlayer";

export default function ProjectDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [project, setProject] = useState<Project | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (id) {
      api.getProject(id)
        .then(setProject)
        .catch(console.error)
        .finally(() => setLoading(false));
    }
  }, [id]);

  if (loading) {
    return <div className="py-12 text-center text-text-secondary">Loading...</div>;
  }

  if (!project) {
    return <div className="py-12 text-center text-text-secondary">Project not found</div>;
  }

  return (
    <div className="mx-auto max-w-3xl">
      <div className="mb-6">
        <h1 className="text-2xl font-bold">{project.title}</h1>
        <div className="mt-1 flex gap-3 text-sm text-text-secondary">
          <span>{project.genre}</span>
          {project.bpm && <span>{project.bpm} BPM</span>}
          {project.key && <span>Key: {project.key}</span>}
          <span className="rounded-full bg-primary/10 px-2 py-0.5 text-xs text-primary">
            {project.status}
          </span>
        </div>
        {project.description && (
          <p className="mt-2 text-sm text-text-secondary">{project.description}</p>
        )}
      </div>

      <div className="space-y-4">
        <h2 className="font-semibold">Segments ({project.segments.length})</h2>
        {project.segments.map((seg) => (
          <div key={seg.id} className="rounded-lg border border-border bg-surface p-4">
            <div className="mb-2 flex items-center justify-between">
              <span className="rounded bg-primary/10 px-2 py-0.5 text-xs font-medium text-primary">
                {seg.type.replace("_", " ")}
              </span>
              <span className="text-xs text-text-secondary">
                {seg.versions.length} version{seg.versions.length !== 1 ? "s" : ""}
              </span>
            </div>
            {seg.lyrics && (
              <pre className="mb-3 whitespace-pre-wrap text-sm text-text-primary">{seg.lyrics}</pre>
            )}
            {seg.selected_version_id && seg.versions.length > 0 && (
              <WaveformPlayer
                audioUrl={`/files/${seg.versions.find((v) => v.id === seg.selected_version_id)?.audio_path}`}
                height={50}
              />
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
