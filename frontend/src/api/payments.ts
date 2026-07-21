import { apiClient } from "./client";

export type PaymentStatus = "open" | "paid";

export const PAYMENT_STATUS_LABELS: Record<PaymentStatus, string> = {
  open: "פתוח",
  paid: "שולם",
};

export interface PaymentRead {
  id: string;
  project_id: string;
  project_name: string | null;
  amount: number;
  due_date: string;
  status: PaymentStatus;
  is_overdue: boolean;
  invoice_number: string | null;
  note: string | null;
  created_at: string;
  archived_at: string | null;
}

export interface PaymentCreatePayload {
  project_id: string;
  amount: number;
  due_date: string;
  invoice_number?: string;
  note?: string;
}

export interface PaymentUpdatePayload {
  amount?: number;
  due_date?: string;
  status?: PaymentStatus;
  invoice_number?: string;
  note?: string;
}

export async function listPayments(projectId?: string): Promise<PaymentRead[]> {
  const { data } = await apiClient.get<PaymentRead[]>("/api/payments", {
    params: projectId ? { project_id: projectId } : undefined,
  });
  return data;
}

export async function createPayment(payload: PaymentCreatePayload): Promise<PaymentRead> {
  const { data } = await apiClient.post<PaymentRead>("/api/payments", payload);
  return data;
}

export async function updatePayment(
  paymentId: string,
  payload: PaymentUpdatePayload
): Promise<PaymentRead> {
  const { data } = await apiClient.patch<PaymentRead>(`/api/payments/${paymentId}`, payload);
  return data;
}

export async function markPaymentPaid(paymentId: string): Promise<PaymentRead> {
  return updatePayment(paymentId, { status: "paid" });
}
