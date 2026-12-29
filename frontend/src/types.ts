export type Member = {
  id: number;
  name: string;
  tier: "standard" | "plus";
  vehicle_connector: "GB_DC" | "GB_AC";
  active: boolean;
};

export type Charger = {
  id: number;
  name: string;
  connector: "GB_DC" | "GB_AC";
  power_kw: number;
  peak_cents_per_kwh: number;
  off_peak_cents_per_kwh: number;
  status: "available" | "maintenance";
};

export type Reservation = {
  id: number;
  charger_id: number;
  member_id: number;
  start_at: string;
  end_at: string;
  status: "confirmed" | "cancelled";
  total_cents: number;
  created_at: string;
  cancelled_at: string | null;
};

export type BookingPayload = {
  charger_id: number;
  member_id: number;
  start_at: string;
  end_at: string;
};
