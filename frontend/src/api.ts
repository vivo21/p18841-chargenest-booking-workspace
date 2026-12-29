import type { BookingPayload, Charger, Member, Reservation } from "./types";

export class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
  });
  const body = await response
    .json()
    .catch(() => ({ detail: "服务返回了无法解析的响应" }));
  if (!response.ok) {
    const message =
      typeof body?.detail === "string" ? body.detail : "请求未能完成，请稍后重试";
    throw new ApiError(response.status, message);
  }
  return body as T;
}

export function fetchMembers(): Promise<Member[]> {
  return request<Member[]>("/api/members");
}

export function fetchChargers(): Promise<Charger[]> {
  return request<Charger[]>("/api/chargers");
}

export function fetchReservations(): Promise<Reservation[]> {
  return request<Reservation[]>("/api/reservations");
}

export function createReservation(payload: BookingPayload): Promise<Reservation> {
  return request<Reservation>("/api/reservations", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function cancelReservation(reservationId: number): Promise<Reservation> {
  return request<Reservation>(`/api/reservations/${reservationId}/cancel`, {
    method: "POST",
  });
}
