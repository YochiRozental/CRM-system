import { apiClient } from "./client";
import type { PartyRead } from "./leads";

export type ProjectStatus = "planning" | "active" | "on_hold" | "completed" | "cancelled";

export const PROJECT_STATUS_LABELS: Record<ProjectStatus, string> = {
  planning: "בתכנון",
  active: "פעיל",
  on_hold: "בהמתנה",
  completed: "הושלם",
  cancelled: "בוטל",
};

export interface ProjectRead {
  id: string;
  party_id: string;
  lead_id: string | null;
  name: string;
  description: string | null;
  status: ProjectStatus;
  created_at: string;
  updated_at: string;
  archived_at: string | null;
  party: PartyRead | null;
}

export async function createProject(payload: {
  party_id: string;
  lead_id?: string;
  name: string;
  description?: string;
}): Promise<ProjectRead> {
  const { data } = await apiClient.post<ProjectRead>("/api/projects", payload);
  return data;
}

export async function listProjects(partyId?: string): Promise<ProjectRead[]> {
  const { data } = await apiClient.get<ProjectRead[]>("/api/projects", {
    params: partyId ? { party_id: partyId } : undefined,
  });
  return data;
}

export async function getProject(projectId: string): Promise<ProjectRead> {
  const { data } = await apiClient.get<ProjectRead>(`/api/projects/${projectId}`);
  return data;
}

export async function updateProjectStatus(
  projectId: string,
  status: ProjectStatus
): Promise<ProjectRead> {
  const { data } = await apiClient.patch<ProjectRead>(`/api/projects/${projectId}/status`, {
    status,
  });
  return data;
}

export async function updateProject(
  projectId: string,
  payload: { name?: string; description?: string }
): Promise<ProjectRead> {
  const { data } = await apiClient.patch<ProjectRead>(`/api/projects/${projectId}`, payload);
  return data;
}

// --- Tasks ---

export type TaskStatus = "open" | "in_progress" | "done" | "cancelled";
export type TaskPriority = "low" | "medium" | "high" | "urgent";
export type PrimaryContextType = "party" | "lead" | "property" | "project";

export const TASK_STATUS_LABELS: Record<TaskStatus, string> = {
  open: "פתוח",
  in_progress: "בטיפול",
  done: "בוצע",
  cancelled: "בוטל",
};

export interface TaskRead {
  id: string;
  party_id: string | null;
  lead_id: string | null;
  property_id: string | null;
  project_id: string | null;
  primary_context_type: PrimaryContextType;
  title: string;
  due_date: string | null;
  priority: TaskPriority;
  status: TaskStatus;
  assigned_user_id: string | null;
  created_at: string;
  archived_at: string | null;
}

export interface TaskContext {
  party_id?: string;
  lead_id?: string;
  property_id?: string;
  project_id?: string;
}

export async function createTask(
  context: TaskContext,
  primaryContextType: PrimaryContextType,
  title: string,
  priority: TaskPriority = "medium"
): Promise<TaskRead> {
  const { data } = await apiClient.post<TaskRead>("/api/tasks", {
    ...context,
    primary_context_type: primaryContextType,
    title,
    priority,
  });
  return data;
}

export async function listTasks(context: TaskContext): Promise<TaskRead[]> {
  const { data } = await apiClient.get<TaskRead[]>("/api/tasks", { params: context });
  return data;
}

export async function updateTaskStatus(taskId: string, status: TaskStatus): Promise<TaskRead> {
  const { data } = await apiClient.patch<TaskRead>(`/api/tasks/${taskId}/status`, { status });
  return data;
}

// --- Project <-> Property links ---

export interface ProjectPropertyLinkItem {
  id: string;
  project_id: string;
  property_id: string;
  notes: string | null;
  property?: { id: string; name: string | null; gush: string | null; helka: string | null } | null;
  project_name?: string | null;
}

export async function linkProjectToProperty(
  projectId: string,
  propertyId: string,
  notes?: string
): Promise<ProjectPropertyLinkItem> {
  const { data } = await apiClient.post<ProjectPropertyLinkItem>("/api/properties/project-links", {
    project_id: projectId,
    property_id: propertyId,
    notes,
  });
  return data;
}

export async function listPropertiesForProject(projectId: string): Promise<ProjectPropertyLinkItem[]> {
  const { data } = await apiClient.get<ProjectPropertyLinkItem[]>(`/api/projects/${projectId}/properties`);
  return data;
}

export async function listProjectsForProperty(propertyId: string): Promise<ProjectPropertyLinkItem[]> {
  const { data } = await apiClient.get<ProjectPropertyLinkItem[]>(`/api/properties/${propertyId}/projects`);
  return data;
}

export interface TimelineEventFull {
  id: string;
  party_id: string | null;
  lead_id: string | null;
  property_id: string | null;
  project_id: string | null;
  event_type: string;
  description: string | null;
  actor_type: string;
  created_at: string;
}

export async function createNote(
  context: TaskContext,
  primaryContextType: PrimaryContextType,
  text: string
): Promise<TimelineEventFull> {
  const { data } = await apiClient.post<TimelineEventFull>("/api/timeline/notes", {
    ...context,
    primary_context_type: primaryContextType,
    text,
  });
  return data;
}

export async function listTimeline(context: TaskContext): Promise<TimelineEventFull[]> {
  const { data } = await apiClient.get<TimelineEventFull[]>("/api/timeline", { params: context });
  return data;
}
