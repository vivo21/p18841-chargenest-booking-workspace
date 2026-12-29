import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "./App";

const members = [
  { id: 1, name: "林夏", tier: "plus", vehicle_connector: "GB_DC", active: true },
  { id: 2, name: "周远", tier: "standard", vehicle_connector: "GB_AC", active: true },
];
const chargers = [
  {
    id: 1,
    name: "松风路 1 号快充",
    connector: "GB_DC",
    power_kw: 60,
    peak_cents_per_kwh: 138,
    off_peak_cents_per_kwh: 88,
    status: "available",
  },
  {
    id: 2,
    name: "梧桐里 1 号慢充",
    connector: "GB_AC",
    power_kw: 7,
    peak_cents_per_kwh: 86,
    off_peak_cents_per_kwh: 52,
    status: "available",
  },
];

function reply(body: unknown) {
  return Promise.resolve({
    ok: true,
    status: 200,
    json: async () => body,
  } as Response);
}

function installFetch(reservations: unknown[]) {
  vi.stubGlobal(
    "fetch",
    vi.fn((input: string) => {
      const path = String(input).split("?")[0];
      if (path === "/api/members") return reply(members);
      if (path === "/api/chargers") return reply(chargers);
      if (path === "/api/reservations") return reply(reservations);
      if (path === "/api/waitlist") return reply([]);
      return Promise.resolve({
        ok: false,
        status: 404,
        json: async () => ({ detail: "接口不存在" }),
      } as Response);
    }),
  );
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("ChargeNest 现有工作台", () => {
  it("shows the page heading, member selector and empty reservation state", async () => {
    installFetch([]);
    render(<App />);
    expect(await screen.findByLabelText("预约会员")).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "ChargeNest 充电预约" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "预约记录" })).toBeInTheDocument();
    expect(screen.getByText(/还没有预约。/)).toBeInTheDocument();
    expect(screen.getByLabelText("充电桩")).toHaveValue("1");
  });

  it("renders an existing confirmed reservation in the table", async () => {
    installFetch([
      {
        id: 10,
        charger_id: 1,
        member_id: 1,
        start_at: "2027-01-05T10:00:00Z",
        end_at: "2027-01-05T12:00:00Z",
        status: "confirmed",
        subtotal_cents: 14904,
        discount_cents: 1490,
        total_cents: 13414,
        refund_cents: 0,
        refund_policy: null,
        version: 1,
        created_at: "2027-01-05T00:00:00Z",
        cancelled_at: null,
      },
    ]);
    render(<App />);
    expect(await screen.findByLabelText("预约会员")).toBeInTheDocument();
    expect(screen.getByText("松风路 1 号快充")).toBeInTheDocument();
    expect(screen.getAllByText("林夏").length).toBeGreaterThan(0);
    expect(screen.getByText("已确认")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "取消预约" })).toBeInTheDocument();
  });
});
