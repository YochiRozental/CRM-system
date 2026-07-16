import { apiClient } from "./client";
import type { TaskPriority, TaskRead } from "./mod003";

export interface TaskTemplateItemInput {
  title: string;
  priority: TaskPriority;
  relative_due_days?: number;
}

export interface TaskTemplateItemRead {
  id: string;
  title: string;
  priority: TaskPriority;
  sequence: number;
  relative_due_days: number | null;
}

export interface TaskTemplateRead {
  id: string;
  name: string;
  description: string | null;
  created_at: string;
  archived_at: string | null;
  items: TaskTemplateItemRead[];
}

export async function createTaskTemplate(
  name: string,
  description: string | undefined,
  items: TaskTemplateItemInput[]
): Promise<TaskTemplateRead> {
  const { data } = await apiClient.post<TaskTemplateRead>("/api/task-templates", {
    name,
    description,
    items,
  });
  return data;
}

export async function listTaskTemplates(): Promise<TaskTemplateRead[]> {
  const { data } = await apiClient.get<TaskTemplateRead[]>("/api/task-templates");
  return data;
}

export async function getTaskTemplate(templateId: string): Promise<TaskTemplateRead> {
  const { data } = await apiClient.get<TaskTemplateRead>(`/api/task-templates/${templateId}`);
  return data;
}

export async function applyTaskTemplate(templateId: string, projectId: string): Promise<TaskRead[]> {
  const { data } = await apiClient.post<TaskRead[]>(`/api/task-templates/${templateId}/apply`, {
    project_id: projectId,
  });
  return data;
}
