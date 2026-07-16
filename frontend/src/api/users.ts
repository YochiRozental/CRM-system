import { apiClient } from "./client";

export interface UserListItem {
  id: string;
  name: string;
  email: string;
}

export async function listUsers(): Promise<UserListItem[]> {
  const { data } = await apiClient.get<UserListItem[]>("/api/users");
  return data;
}
