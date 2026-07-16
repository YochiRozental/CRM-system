import { apiClient } from "./client";
import type { PartyRead } from "./leads";

export interface CustomerListItem {
  party: PartyRead;
  active_roles: string[];
}

export interface PartyRoleReadItem {
  id: string;
  role_type: string;
  status: string;
  valid_from: string;
  valid_to: string | null;
}

export interface PartyRelationshipReadItem {
  id: string;
  from_party_id: string;
  to_party_id: string;
  role: string;
  is_primary: boolean;
  notes: string | null;
  from_party: PartyRead | null;
  to_party: PartyRead | null;
}

export interface PartyPropertyLinkReadItem {
  id: string;
  party_id: string;
  property_id: string;
  relation_type: string;
  ownership_percent: number | null;
  verified: boolean;
  party: PartyRead | null;
}

export interface CustomerDetail {
  party: PartyRead;
  roles: PartyRoleReadItem[];
  relationships: PartyRelationshipReadItem[];
  property_links: PartyPropertyLinkReadItem[];
}

export async function listCustomers(): Promise<CustomerListItem[]> {
  const { data } = await apiClient.get<CustomerListItem[]>("/api/customers");
  return data;
}

export async function getCustomer(partyId: string): Promise<CustomerDetail> {
  const { data } = await apiClient.get<CustomerDetail>(`/api/customers/${partyId}`);
  return data;
}

export interface OrganizationRead {
  party_id: string;
  legal_name: string;
  trade_name: string | null;
  company_number: string | null;
  org_type: string | null;
  parent_party_id: string | null;
  party: PartyRead;
}

export interface CreateOrganizationPayload {
  legal_name: string;
  trade_name?: string;
  company_number?: string;
  phone?: string;
  email?: string;
  city?: string;
}

export async function listOrganizations(): Promise<OrganizationRead[]> {
  const { data } = await apiClient.get<OrganizationRead[]>("/api/organizations");
  return data;
}

export async function getOrganization(partyId: string): Promise<OrganizationRead> {
  const { data } = await apiClient.get<OrganizationRead>(`/api/organizations/${partyId}`);
  return data;
}

export async function createOrganization(
  payload: CreateOrganizationPayload
): Promise<OrganizationRead> {
  const { data } = await apiClient.post<OrganizationRead>("/api/organizations", payload);
  return data;
}

export interface PropertyRead {
  id: string;
  name: string | null;
  property_type: string | null;
  address: string | null;
  city: string | null;
  authority: string | null;
  gush: string | null;
  helka: string | null;
  sub_helka: string | null;
  plan_number: string | null;
  ownership_status: string | null;
  created_at: string;
  archived_at: string | null;
}

export interface CreatePropertyPayload {
  name?: string;
  property_type?: string;
  address?: string;
  city?: string;
  authority?: string;
  gush?: string;
  helka?: string;
  sub_helka?: string;
}

export async function listProperties(): Promise<PropertyRead[]> {
  const { data } = await apiClient.get<PropertyRead[]>("/api/properties");
  return data;
}

export async function getProperty(propertyId: string): Promise<PropertyRead> {
  const { data } = await apiClient.get<PropertyRead>(`/api/properties/${propertyId}`);
  return data;
}

export async function getPropertyLinks(propertyId: string): Promise<PartyPropertyLinkReadItem[]> {
  const { data } = await apiClient.get<PartyPropertyLinkReadItem[]>(
    `/api/properties/${propertyId}/links`
  );
  return data;
}

export async function createProperty(payload: CreatePropertyPayload): Promise<PropertyRead> {
  const { data } = await apiClient.post<PropertyRead>("/api/properties", payload);
  return data;
}

export async function updateProperty(
  propertyId: string,
  payload: Partial<CreatePropertyPayload>
): Promise<PropertyRead> {
  const { data } = await apiClient.patch<PropertyRead>(`/api/properties/${propertyId}`, payload);
  return data;
}

export const PROPERTY_RELATION_LABELS: Record<string, string> = {
  owner: "בעלים",
  leaseholder: "חוכר",
  tenant: "שוכר",
  orderer: "מזמין",
  payer: "משלם",
  developer: "יזם",
  org_representative: "נציג ארגון",
  project_manager: "מנהל פרויקט",
  lawyer: "עורך דין",
  approving_authority: "רשות מאשרת",
  user_of_property: "משתמש בנכס",
};

export async function linkPartyToProperty(
  partyId: string,
  propertyId: string,
  relationType: string
): Promise<PartyPropertyLinkReadItem> {
  const { data } = await apiClient.post<PartyPropertyLinkReadItem>("/api/properties/links", {
    party_id: partyId,
    property_id: propertyId,
    relation_type: relationType,
  });
  return data;
}

export async function createRelationship(
  fromPartyId: string,
  toPartyId: string,
  role: string,
  isPrimary = false
): Promise<PartyRelationshipReadItem> {
  const { data } = await apiClient.post<PartyRelationshipReadItem>("/api/relationships", {
    from_party_id: fromPartyId,
    to_party_id: toPartyId,
    role,
    is_primary: isPrimary,
  });
  return data;
}
