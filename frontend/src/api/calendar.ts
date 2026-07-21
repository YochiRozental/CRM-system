import { apiClient } from "./client";

export interface MeetingRead {
  id: string;
  title: string;
  description: string | null;
  location: string | null;
  start_time: string;
  end_time: string | null;
  party_id: string | null;
  lead_id: string | null;
  property_id: string | null;
  project_id: string | null;
  assigned_user_id: string | null;
  assigned_user_name: string | null;
}

export interface CreateMeetingPayload {
  title: string;
  description?: string;
  location?: string;
  start_time: string;
  end_time?: string;
  party_id?: string;
  lead_id?: string;
  property_id?: string;
  project_id?: string;
  assigned_user_id?: string;
}

export async function createMeeting(payload: CreateMeetingPayload): Promise<MeetingRead> {
  const { data } = await apiClient.post<MeetingRead>("/api/meetings", payload);
  return data;
}

export async function listMeetings(startIso: string, endIso: string): Promise<MeetingRead[]> {
  const { data } = await apiClient.get<MeetingRead[]>("/api/meetings", {
    params: { start: startIso, end: endIso },
  });
  return data;
}

export async function updateMeeting(
  meetingId: string,
  payload: Partial<CreateMeetingPayload>
): Promise<MeetingRead> {
  const { data } = await apiClient.patch<MeetingRead>(`/api/meetings/${meetingId}`, payload);
  return data;
}

export interface CalendarItem {
  id: string;
  item_type: "task" | "meeting" | "lead";
  title: string;
  date: string;
  start_time: string | null;
  end_time: string | null;
  status: string | null;
  priority: string | null;
  location: string | null;
  assigned_user_name: string | null;
}

export async function getWorkBoard(startDate: string, endDate: string): Promise<CalendarItem[]> {
  const { data } = await apiClient.get<CalendarItem[]>("/api/calendar", {
    params: { start_date: startDate, end_date: endDate },
  });
  return data;
}
