export function formatYuan(cents: number): string {
  return `¥${(cents / 100).toFixed(2)}`;
}

export function shanghaiLocalToIso(value: string): string | null {
  if (!value) {
    return null;
  }
  const normalized = value.length === 16 ? `${value}:00` : value;
  const parsed = new Date(`${normalized}+08:00`);
  if (Number.isNaN(parsed.getTime())) {
    return null;
  }
  return parsed.toISOString();
}

export function formatShanghai(iso: string): string {
  const shanghai = new Date(new Date(iso).getTime() + 8 * 60 * 60 * 1000);
  return shanghai.toISOString().slice(0, 16).replace("T", " ");
}

export function formatShanghaiTime(iso: string): string {
  const shanghai = new Date(new Date(iso).getTime() + 8 * 60 * 60 * 1000);
  return shanghai.toISOString().slice(11, 16);
}

export function connectorLabel(value: string): string {
  return value === "GB_DC" ? "国标直流" : "国标交流";
}

export function statusLabel(value: string): string {
  if (value === "confirmed") {
    return "已确认";
  }
  if (value === "cancelled") {
    return "已取消";
  }
  return value;
}

export function memberLabel(member: { name: string; tier: string }): string {
  return `${member.name} · ${member.tier === "plus" ? "会员" : "普通"}`;
}
