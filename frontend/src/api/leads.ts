import { apiClient } from "./client";

export interface PartyRead {
  id: string;
  party_type: "person" | "organization";
  display_name: string;
  phone_raw: string | null;
  email_raw: string | null;
  city: string | null;
}

export interface PartyCandidate {
  party_id: string;
  party_type: "person" | "organization";
  display_name: string;
  phone: string | null;
  email: string | null;
}

export type LeadStatus =
  | "new"
  | "awaiting_questionnaire"
  | "awaiting_review"
  | "in_progress"
  | "meeting_scheduled"
  | "not_relevant"
  | "potential"
  | "proposal_sent"
  | "awaiting_decision"
  | "signed"
  | "rejected";

export const LEAD_STATUS_LABELS: Record<LeadStatus, string> = {
  new: "חדש",
  awaiting_questionnaire: "ממתין לשאלון",
  awaiting_review: "ממתין לבדיקה",
  in_progress: "בטיפול",
  meeting_scheduled: "פגישה נקבעה",
  not_relevant: "לא רלוונטי",
  potential: "פוטנציאלי",
  proposal_sent: "בהצעת מחיר",
  awaiting_decision: "ממתין להחלטה",
  signed: "נחתם",
  rejected: "נדחה",
};

export interface LeadRead {
  id: string;
  party_id: string;
  status: LeadStatus;
  source: string | null;
  campaign_id: string | null;
  classification: Record<string, unknown> | null;
  business_info: Record<string, unknown> | null;
  assigned_user_id: string | null;
  assigned_user_name: string | null;
  reminder_date: string | null;
  created_at: string;
  updated_at: string;
  archived_at: string | null;
  party: PartyRead | null;
}

export interface LeadCreateResponse {
  lead: LeadRead | null;
  duplicate_candidates: PartyCandidate[];
}

export interface TimelineEventRead {
  id: string;
  event_type: string;
  description: string | null;
  actor_type: string;
  created_at: string;
}

export interface CreateLeadPayload {
  existing_party_id?: string;
  person?: { first_name: string; last_name: string; national_id?: string };
  organization?: { legal_name: string; trade_name?: string; company_number?: string };
  phone?: string;
  email?: string;
  address?: string;
  city?: string;
  source?: string;
  assigned_user_id?: string;
  reminder_date?: string;
  force_create_new_party?: boolean;
}

export async function createLead(payload: CreateLeadPayload): Promise<LeadCreateResponse> {
  const { data } = await apiClient.post<LeadCreateResponse>("/api/leads", payload);
  return data;
}

export async function listLeads(): Promise<LeadRead[]> {
  const { data } = await apiClient.get<LeadRead[]>("/api/leads");
  return data;
}

export async function getLead(leadId: string): Promise<LeadRead> {
  const { data } = await apiClient.get<LeadRead>(`/api/leads/${leadId}`);
  return data;
}

export async function getLeadTimeline(leadId: string): Promise<TimelineEventRead[]> {
  const { data } = await apiClient.get<TimelineEventRead[]>(`/api/leads/${leadId}/timeline`);
  return data;
}

export async function updateLeadStatus(
  leadId: string,
  newStatus: LeadStatus,
  reason?: string
): Promise<LeadRead> {
  const { data } = await apiClient.patch<LeadRead>(`/api/leads/${leadId}/status`, {
    status: newStatus,
    reason,
  });
  return data;
}

export async function updateLeadDetails(
  leadId: string,
  payload: { assigned_user_id?: string; reminder_date?: string | null }
): Promise<LeadRead> {
  const { data } = await apiClient.patch<LeadRead>(`/api/leads/${leadId}`, payload);
  return data;
}

export interface ConvertLeadPayload {
  note?: string;
  phone?: string;
  email?: string;
  address?: string;
  city?: string;
  preferred_payment_terms?: string;
  assigned_account_manager_id?: string;
  customer_notes?: string;
}

export async function convertLead(leadId: string, payload: ConvertLeadPayload): Promise<LeadRead> {
  const { data } = await apiClient.post<LeadRead>(`/api/leads/${leadId}/convert`, payload);
  return data;
}
