import { apiClient } from "./client";

export interface LeadMessageRead {
  id: string;
  lead_id: string;
  author_user_id: string;
  author_name: string | null;
  body: string;
  created_at: string;
}

export async function listLeadMessages(leadId: string): Promise<LeadMessageRead[]> {
  const { data } = await apiClient.get<LeadMessageRead[]>(`/api/leads/${leadId}/messages`);
  return data;
}

export async function createLeadMessage(leadId: string, body: string): Promise<LeadMessageRead> {
  const { data } = await apiClient.post<LeadMessageRead>(`/api/leads/${leadId}/messages`, { body });
  return data;
}
