import { apiClient } from "./client";

export type TaskDateField = "due_date" | "created_at";
export type LeadDateField = "reminder_date" | "created_at";

export interface WorkBoardPreferences {
  show_tasks: boolean;
  show_meetings: boolean;
  show_leads: boolean;
  task_date_field: TaskDateField;
  lead_date_field: LeadDateField;
}

export async function getWorkBoardPreferences(): Promise<WorkBoardPreferences> {
  const { data } = await apiClient.get<WorkBoardPreferences>("/api/preferences/work-board");
  return data;
}

export async function updateWorkBoardPreferences(
  payload: Partial<WorkBoardPreferences>
): Promise<WorkBoardPreferences> {
  const { data } = await apiClient.patch<WorkBoardPreferences>("/api/preferences/work-board", payload);
  return data;
}
