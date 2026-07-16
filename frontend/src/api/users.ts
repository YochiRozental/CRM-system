import { apiClient } from "./client";

export interface UserListItem {
  id: string;
  name: string;
  email: string;
}

export interface UserFullRead {
  id: string;
  name: string;
  email: string;
  is_active: boolean;
  role_id: string | null;
  role_name: string | null;
}

export interface RoleListItem {
  id: string;
  name: string;
  description: string | null;
}

export async function listUsers(): Promise<UserListItem[]> {
  const { data } = await apiClient.get<UserListItem[]>("/api/users");
  return data;
}

export async function listUsersFull(): Promise<UserFullRead[]> {
  const { data } = await apiClient.get<UserFullRead[]>("/api/users/full");
  return data;
}

export async function listRoles(): Promise<RoleListItem[]> {
  const { data } = await apiClient.get<RoleListItem[]>("/api/users/roles");
  return data;
}

export async function createUser(payload: {
  name: string;
  email: string;
  password: string;
  role_name?: string;
}): Promise<UserFullRead> {
  const { data } = await apiClient.post<UserFullRead>("/api/users", payload);
  return data;
}
