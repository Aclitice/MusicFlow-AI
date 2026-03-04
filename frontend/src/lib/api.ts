const API_BASE = process.env.NEXT_PUBLIC_API_URL || "";

async function request<T>(
  path: string,
  options?: RequestInit
): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...options?.headers },
    ...options,
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || "Request failed");
  }
  return res.json();
}

export const api = {
  // Settings
  getSettings: () => request<Settings>("/api/settings"),
  updateSettings: (data: Partial<Settings>) =>
    request<Settings>("/api/settings", {
      method: "PUT",
      body: JSON.stringify(data),
    }),
  testProvider: (provider: string) =>
    request<{ status: string; message?: string }>(
      `/api/settings/test/${provider}`,
      { method: "POST" }
    ),

  // Projects
  listProjects: () => request<ProjectListItem[]>("/api/projects"),
  createProject: (data: CreateProjectInput) =>
    request<Project>("/api/projects", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  getProject: (id: string) => request<Project>(`/api/projects/${id}`),
  updateProject: (id: string, data: Partial<CreateProjectInput>) =>
    request<Project>(`/api/projects/${id}`, {
      method: "PUT",
      body: JSON.stringify(data),
    }),
  deleteProject: (id: string) =>
    request(`/api/projects/${id}`, { method: "DELETE" }),

  // Segments
  updateSegment: (id: string, data: Partial<SegmentUpdate>) =>
    request<Segment>(`/api/segments/${id}`, {
      method: "PUT",
      body: JSON.stringify(data),
    }),
  generateSegment: (id: string, data?: { prompt_override?: string; duration_sec?: number }) =>
    request<Task>(`/api/segments/${id}/generate`, {
      method: "POST",
      body: JSON.stringify(data || {}),
    }),
  selectVersion: (segmentId: string, versionId: string) =>
    request<Segment>(`/api/segments/${segmentId}/select/${versionId}`, {
      method: "PUT",
    }),

  // Create workflow
  generateLyrics: (data: { project_id: string; theme?: string; mood?: string; language?: string }) =>
    request<{ task_id: string }>("/api/create/lyrics", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  getArrangement: (data: { project_id: string; genre?: string; mood?: string }) =>
    request<{ task_id: string }>("/api/create/arrangement", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  stitchProject: (projectId: string, crossfade_sec?: number) =>
    request<{ task_id: string }>(`/api/create/stitch/${projectId}`, {
      method: "POST",
      body: JSON.stringify({ crossfade_sec: crossfade_sec || 0.5 }),
    }),

  // Transform workflow
  uploadAndAnalyze: async (file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    const res = await fetch(`${API_BASE}/api/transform/upload`, {
      method: "POST",
      body: formData,
    });
    if (!res.ok) throw new Error("Upload failed");
    return res.json() as Promise<{ task_id: string }>;
  },
  separateAudio: (taskId: string) =>
    request<{ task_id: string }>("/api/transform/separate", {
      method: "POST",
      body: JSON.stringify({ task_id: taskId }),
    }),
  convertVoice: (data: { audio_path: string; voice_model_id: string; transpose?: number }) =>
    request<{ task_id: string }>("/api/transform/convert", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  restyleAudio: (data: { audio_path: string; target_style: string; prompt?: string }) =>
    request<{ task_id: string }>("/api/transform/restyle", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  remixAudio: (data: { vocals_path: string; accompaniment_path: string }) =>
    request<{ task_id: string }>("/api/transform/remix", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  // Tasks
  getTask: (id: string) => request<Task>(`/api/tasks/${id}`),

  // Voice models
  listVoiceModels: () => request<VoiceModel[]>("/api/voice-models"),

  // Health
  health: () => request<{ status: string; services: Record<string, string> }>("/api/health"),
};

// Types
export interface Settings {
  llm_provider: string;
  llm_api_key: string | null;
  llm_model: string;
  llm_base_url: string;
  music_provider: string;
  music_api_key: string | null;
  music_model: string;
  search_provider: string | null;
  search_api_key: string | null;
}

export interface ProjectListItem {
  id: string;
  title: string;
  genre: string;
  status: string;
  created_at: string;
}

export interface CreateProjectInput {
  title: string;
  genre?: string;
  bpm?: number;
  key?: string;
  description?: string;
}

export interface SegmentVersion {
  id: string;
  audio_path: string;
  generation_params: Record<string, unknown> | null;
  duration_sec: number | null;
  created_at: string;
}

export interface Segment {
  id: string;
  project_id: string;
  type: string;
  order: number;
  lyrics: string | null;
  prompt_override: string | null;
  selected_version_id: string | null;
  versions: SegmentVersion[];
  created_at: string;
}

export interface SegmentUpdate {
  type?: string;
  order?: number;
  lyrics?: string;
  prompt_override?: string;
  selected_version_id?: string;
}

export interface Project {
  id: string;
  title: string;
  genre: string;
  bpm: number | null;
  key: string | null;
  description: string | null;
  reference_audio_path: string | null;
  status: string;
  segments: Segment[];
  created_at: string;
}

export interface Task {
  id: string;
  type: string;
  status: string;
  progress: number;
  stage: string | null;
  input_params?: Record<string, unknown> | null;
  result_filename: string | null;
  error_message: string | null;
  created_at: string;
}

export interface VoiceModel {
  id: string;
  name: string;
  description: string | null;
  created_at: string;
}
