import { apiClient } from "./client";

export interface PartyEditRead {
  id: string;
  party_type: "person" | "organization";
  phone: string | null;
  email: string | null;
  address: string | null;
  city: string | null;
  preferred_language: string | null;
  preferred_channel: string | null;
  first_name: string | null;
  last_name: string | null;
  national_id: string | null;
  legal_name: string | null;
  trade_name: string | null;
  company_number: string | null;
  org_type: string | null;
}

export interface PartyUpdatePayload {
  phone?: string;
  email?: string;
  address?: string;
  city?: string;
  first_name?: string;
  last_name?: string;
  national_id?: string;
  legal_name?: string;
  trade_name?: string;
  company_number?: string;
  org_type?: string;
}

export async function getPartyEdit(partyId: string): Promise<PartyEditRead> {
  const { data } = await apiClient.get<PartyEditRead>(`/api/parties/${partyId}`);
  return data;
}

export async function updateParty(
  partyId: string,
  payload: PartyUpdatePayload
): Promise<PartyEditRead> {
  const { data } = await apiClient.patch<PartyEditRead>(`/api/parties/${partyId}`, payload);
  return data;
}
