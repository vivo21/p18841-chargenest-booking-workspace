import { useEffect, useMemo, useState } from "react";
import {
  ApiError,
  cancelReservation,
  createReservation,
  fetchChargers,
  fetchMembers,
  fetchReservations,
} from "./api";
import {
  connectorLabel,
  formatShanghai,
  formatShanghaiTime,
  formatYuan,
  memberLabel,
  shanghaiLocalToIso,
  statusLabel,
} from "./format";
import type { Charger, Member, Reservation } from "./types";

function errorMessage(error: unknown): string {
  if (error instanceof ApiError || error instanceof Error) {
    return error.message;
  }
  return "请求未能完成，请稍后重试";
}

function formatRange(startAt: string, endAt: string): string {
  const start = formatShanghai(startAt);
  const end = formatShanghai(endAt);
  if (start.slice(0, 10) === end.slice(0, 10)) {
    return `${start}–${end.slice(11)}`;
  }
  return `${start} 至 ${end}`;
}

export default function App() {
  const [members, setMembers] = useState<Member[]>([]);
  const [chargers, setChargers] = useState<Charger[]>([]);
  const [reservations, setReservations] = useState<Reservation[]>([]);
  const [memberId, setMemberId] = useState(0);
  const [chargerId, setChargerId] = useState(0);
  const [startLocal, setStartLocal] = useState("");
  const [endLocal, setEndLocal] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  async function loadLists() {
    const [memberRows, chargerRows, reservationRows] = await Promise.all([
      fetchMembers(),
      fetchChargers(),
      fetchReservations(),
    ]);
    setMembers(memberRows);
    setChargers(chargerRows);
    setReservations(reservationRows);
    setMemberId((current) => current || memberRows.find((row) => row.active)?.id || memberRows[0]?.id || 0);
    setChargerId((current) => current || chargerRows.find((row) => row.status === "available")?.id || chargerRows[0]?.id || 0);
  }

  useEffect(() => {
    let cancelled = false;
    loadLists()
      .catch((reason) => {
        if (!cancelled) {
          setError(errorMessage(reason));
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false);
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const memberMap = useMemo(
    () => new Map(members.map((member) => [member.id, member])),
    [members],
  );
  const chargerMap = useMemo(
    () => new Map(chargers.map((charger) => [charger.id, charger])),
    [chargers],
  );

  async function handleCreate() {
    setError("");
    setMessage("");
    const start = shanghaiLocalToIso(startLocal);
    const end = shanghaiLocalToIso(endLocal);
    if (!start || !end) {
      setError("请选择完整的开始时间和结束时间");
      return;
    }
    try {
      const created = await createReservation({
        charger_id: chargerId,
        member_id: memberId,
        start_at: start,
        end_at: end,
      });
      setMessage(`预约成功，订单 #${created.id}`);
      await loadLists();
    } catch (reason) {
      setError(errorMessage(reason));
    }
  }

  async function handleCancel(id: number) {
    setError("");
    setMessage("");
    try {
      await cancelReservation(id);
      setMessage("预约已取消");
      await loadLists();
    } catch (reason) {
      setError(errorMessage(reason));
    }
  }

  if (loading) {
    return <div className="app-shell centered">正在加载预约数据…</div>;
  }

  return (
    <div className="app-shell">
      <header className="hero">
        <div>
          <p className="eyebrow">社区充电预约工作台</p>
          <h1>ChargeNest 充电预约</h1>
          <p className="hero-copy">选择会员、充电桩与时间，完成一笔充电位预约。</p>
        </div>
        <label className="member-field">
          预约会员
          <select
            id="member-select"
            aria-label="预约会员"
            value={memberId}
            onChange={(event) => setMemberId(Number(event.target.value))}
          >
            {members.map((member) => (
              <option key={member.id} value={member.id}>
                {memberLabel(member)}
              </option>
            ))}
          </select>
        </label>
      </header>

      <main className="layout">
        <section className="panel" aria-labelledby="booking-title">
          <p className="eyebrow">预约录入</p>
          <h2 id="booking-title">新建预约</h2>
          <div className="form-grid">
            <label>
              充电桩
              <select
                aria-label="充电桩"
                value={chargerId}
                onChange={(event) => setChargerId(Number(event.target.value))}
              >
                {chargers.map((charger) => (
                  <option key={charger.id} value={charger.id}>
                    {charger.name} · {connectorLabel(charger.connector)} · {charger.power_kw} 千瓦
                  </option>
                ))}
              </select>
            </label>
            <label>
              开始时间（北京时间）
              <input
                aria-label="开始时间"
                type="datetime-local"
                value={startLocal}
                onChange={(event) => setStartLocal(event.target.value)}
              />
            </label>
            <label>
              结束时间（北京时间）
              <input
                aria-label="结束时间"
                type="datetime-local"
                value={endLocal}
                onChange={(event) => setEndLocal(event.target.value)}
              />
            </label>
          </div>
          <div className="form-actions">
            <button type="button" className="button primary" onClick={handleCreate}>
              提交预约
            </button>
          </div>
          {error && <p role="alert" className="message error">{error}</p>}
          {message && <p role="status" className="message success">{message}</p>}
        </section>

        <section className="panel" aria-labelledby="reservations-title">
          <p className="eyebrow">全站视图</p>
          <h2 id="reservations-title">预约记录</h2>
          {reservations.length === 0 ? (
            <div className="empty-state">还没有预约。</div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>充电桩</th>
                  <th>会员</th>
                  <th>时间</th>
                  <th>状态</th>
                  <th>金额</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                {reservations.map((reservation) => (
                  <tr key={reservation.id}>
                    <td>{chargerMap.get(reservation.charger_id)?.name || `充电桩 ${reservation.charger_id}`}</td>
                    <td>{memberMap.get(reservation.member_id)?.name || `会员 ${reservation.member_id}`}</td>
                    <td>{formatRange(reservation.start_at, reservation.end_at)}</td>
                    <td>{statusLabel(reservation.status)}</td>
                    <td>{formatYuan(reservation.total_cents)}</td>
                    <td>
                      {reservation.status === "confirmed" && (
                        <button
                          type="button"
                          className="text-button"
                          onClick={() => handleCancel(reservation.id)}
                        >
                          取消预约
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>
      </main>
    </div>
  );
}
