"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, ProjectListItem } from "@/lib/api";

export default function ProjectsPage() {
  const [projects, setProjects] = useState<ProjectListItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.listProjects()
      .then(setProjects)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const handleDelete = async (id: string) => {
    await api.deleteProject(id);
    setProjects((prev) => prev.filter((p) => p.id !== id));
  };

  if (loading) {
    return <div className="py-12 text-center text-text-secondary">Loading projects...</div>;
  }

  return (
    <div className="mx-auto max-w-3xl">
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-bold">Projects</h1>
        <Link
          href="/create"
          className="rounded-lg bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary-hover"
        >
          New Project
        </Link>
      </div>

      {projects.length === 0 ? (
        <div className="rounded-xl border border-border bg-surface p-12 text-center">
          <p className="text-text-secondary">No projects yet.</p>
          <Link href="/create" className="mt-2 inline-block text-sm text-primary hover:underline">
            Create your first song
          </Link>
        </div>
      ) : (
        <div className="space-y-3">
          {projects.map((project) => (
            <div
              key={project.id}
              className="flex items-center justify-between rounded-lg border border-border bg-surface p-4 transition-colors hover:bg-surface-hover"
            >
              <div>
                <Link
                  href={`/projects/${project.id}`}
                  className="font-medium hover:text-primary"
                >
                  {project.title}
                </Link>
                <div className="mt-1 flex gap-3 text-xs text-text-secondary">
                  <span>{project.genre}</span>
                  <span>{new Date(project.created_at).toLocaleDateString()}</span>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <span
                  className={`rounded-full px-2.5 py-0.5 text-xs ${
                    project.status === "completed"
                      ? "bg-green-400/10 text-green-400"
                      : project.status === "in_progress"
                      ? "bg-primary/10 text-primary"
                      : "bg-surface text-text-secondary"
                  }`}
                >
                  {project.status}
                </span>
                <button
                  onClick={() => handleDelete(project.id)}
                  className="text-xs text-red-400 hover:underline"
                >
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
