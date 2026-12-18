import { useEffect, useState } from "react";
import { createRental, fetchDevices, fetchHealth, fetchRentals, fetchRental, rentalAction, fetchReturnReport } from "./api/rentalsApi";

const INITIAL_FORM = {
  deviceId: "",
  customerName: "",
  startDate: "2026-12-24",
  endDate: "2026-12-25",
};

const STATUS_LABELS = {
  RESERVED: "Đã đặt",
  PICKED_UP: "Đang thuê",
  RETURNED: "Đã trả",
  CANCELLED: "Đã huỷ",
};

const money = (value) => `${Number(value || 0).toLocaleString("vi-VN")} VND`;

export default function App() {
  const [today, setToday] = useState("...");
  const [devices, setDevices] = useState([]);
  const [rentals, setRentals] = useState([]);
  const [form, setForm] = useState(INITIAL_FORM);
  const [filters, setFilters] = useState({ status: "", category: "", date: "" });
  const [banner, setBanner] = useState(null);

  const [detail, setDetail] = useState(null);
  const [action, setAction] = useState(null);
  const [value, setValue] = useState("");
  const [busy, setBusy] = useState(false);
  const [reportDates, setReportDates] = useState({ from: "2026-12-01", to: "2026-12-21" });
  const [report, setReport] = useState(null);
  const fail = err => setBanner({ type: "err", text: err.message });
  async function showDetail(id) {
    try { setDetail(await fetchRental(id)); } catch (err) { fail(err); }
  }
  async function submitAction(event) {
    event.preventDefault(); setBusy(true);
    try {
      const payload = action.type === "extend" ? { newEndDate: value } :
        action.type === "return" && value !== "" ? { damageFee: Number(value) } : {};
      const data = await rentalAction(action.rental.id, action.type, payload);
      setBanner({ type: "ok", text: `Đã cập nhật đơn #${data.rental.id}${data.fee !== undefined ? ` · Phí gia hạn: ${money(data.fee)}` : ""}` });
      await showDetail(data.rental.id); setAction(null); setReport(null); await refreshList();
    } catch (err) { fail(err); } finally { setBusy(false); }
  }
  function openAction(rental, type) { setAction({ rental, type }); setValue(""); }
  async function loadReport(event) {
    event.preventDefault();
    try { setReport(await fetchReturnReport(reportDates)); }
    catch (err) { setReport(null); fail(err); }
  }

  async function refreshList(nextFilters = filters) {
    try {
      const [healthData, rentalsData] = await Promise.all([fetchHealth(), fetchRentals(nextFilters)]);
      setToday(healthData.today);
      setRentals(rentalsData.rentals);
    } catch (err) {
      setBanner({ type: "err", text: err.message });
    }
  }

  useEffect(() => {
    refreshList();
    fetchDevices()
      .then((data) => {
        setDevices(data.devices);
        setForm(current => ({ ...current, deviceId: current.deviceId || String(data.devices[0]?.id || "") }));
      })
      .catch((err) => setBanner({ type: "err", text: err.message }));
  }, []);

  async function handleCreate(event) {
    event.preventDefault();
    try {
      const data = await createRental({ ...form, deviceId: Number(form.deviceId) });
      setBanner({ type: "ok", text: `Đã tạo đơn #${data.rental.id}` });
      setForm({ ...INITIAL_FORM, deviceId: form.deviceId });
      await refreshList();
    } catch (err) {
      setBanner({ type: "err", text: err.message });
    }
  }

  function changeFilter(field, value) {
    const next = { ...filters, [field]: value };
    setFilters(next);
    refreshList(next);
  }

  return (
    <div>
      <h1>LensHub</h1>
      <div className="meta">Quản lý thuê thiết bị chụp ảnh · Ngày hệ thống: {today}</div>

      {banner && <div role="status" className={`banner ${banner.type}`}>{banner.text}</div>}

      <div className="card">
        <h3>Tạo đơn thuê</h3>
        <form className="form-grid" onSubmit={handleCreate}>
          <select required aria-label="Thiết bị" value={form.deviceId} onChange={(e) => setForm({ ...form, deviceId: e.target.value })}>
            {devices.map((device) => (
              <option key={device.id} value={device.id}>
                {device.name} ({money(device.dailyRate)}/ngày)
              </option>
            ))}
          </select>
          <input
            required
            maxLength={100}
            placeholder="Tên khách"
            value={form.customerName}
            onChange={(e) => setForm({ ...form, customerName: e.target.value })}
          />
          <span />
          <label>
            Từ ngày <input type="date" value={form.startDate} onChange={(e) => setForm({ ...form, startDate: e.target.value })} />
          </label>
          <label>
            Đến ngày <input type="date" value={form.endDate} onChange={(e) => setForm({ ...form, endDate: e.target.value })} />
          </label>
          <button type="submit">Tạo đơn</button>
        </form>
      </div>

      <div className="card">
        <div className="filter-row">
          <label>Loại thiết bị <select value={filters.category} onChange={(e) => changeFilter("category", e.target.value)}>
            <option value="">Tất cả loại</option><option value="CAMERA">Máy ảnh</option><option value="LENS">Ống kính</option>
          </select></label>
          <select aria-label="Trạng thái" value={filters.status} onChange={(e) => changeFilter("status", e.target.value)}>
            <option value="">Tất cả trạng thái</option>
            {Object.entries(STATUS_LABELS).map(([value, label]) => (
              <option key={value} value={value}>{label}</option>
            ))}
          </select>
          <label>
            Đang thuê vào ngày <input type="date" value={filters.date} onChange={(e) => changeFilter("date", e.target.value)} />
          </label>
        </div>
        <div className="table-scroll"><table>
          <thead>
            <tr>
              <th>ID</th><th>Thiết bị</th><th>Khách</th><th>Thời gian</th><th>Tiền thuê</th><th>Cọc</th><th>Trạng thái</th><th>Thao tác</th>
            </tr>
          </thead>
          <tbody>
            {rentals.map((rental) => (
              <tr key={rental.id}>
                <td>{rental.id}</td>
                <td>{rental.device?.name}</td>
                <td>{rental.customerName}</td>
                <td>{rental.startDate} → {rental.endDate}</td>
                <td>{money(rental.rentalFee + rental.extensionFee)}</td>
                <td>{money(rental.deposit)}</td>
                <td>{STATUS_LABELS[rental.status] || rental.status}</td>
                <td><div className="actions">
                  <button className="secondary" onClick={() => showDetail(rental.id)}>Chi tiết / Lịch sử</button>
                  {rental.status === "RESERVED" && <button onClick={() => openAction(rental, "pickup")}>Nhận máy</button>}
                  {["RESERVED", "PICKED_UP"].includes(rental.status) && <button onClick={() => openAction(rental, "extend")}>Gia hạn</button>}
                  {rental.status === "PICKED_UP" && <button onClick={() => openAction(rental, "return")}>Trả máy</button>}
                </div></td>
              </tr>
            ))}
          </tbody>
        </table></div>
      </div>
      {action && <section className="card" aria-label="Thao tác đơn thuê">
        <h3>{{pickup: "Nhận máy", extend: "Gia hạn", return: "Trả máy"}[action.type]} · Đơn #{action.rental.id}</h3>
        <p>{action.rental.device?.name} · {action.rental.customerName} · Kết thúc: {action.rental.endDate}</p>
        <form onSubmit={submitAction} className="filter-row">
          {action.type === "extend" && <label>Ngày trả mới <input required type="date" value={value} onChange={e => setValue(e.target.value)} /></label>}
          {action.type === "return" && <label>Phí hư hỏng (VND, để trống = 0) <input type="number" min="0" max="2147483647" step="1" value={value} onChange={e => setValue(e.target.value)} /></label>}
          <button disabled={busy} type="submit">{busy ? "Đang xử lý…" : "Xác nhận"}</button>
          <button disabled={busy} className="secondary" type="button" onClick={() => setAction(null)}>Đóng</button>
        </form>
        {action.type === "return" && <p>Trả sớm giữ nguyên tiền thuê và phí gia hạn. Hoàn cọc sau khi trừ phí trễ và hư hỏng.</p>}
      </section>}
      {detail && <section className="card" aria-label="Chi tiết đơn thuê">
        <h3>Chi tiết đơn #{detail.rental.id} · {STATUS_LABELS[detail.rental.status]}</h3>
        <p>{detail.rental.customerName} · {detail.rental.device?.name} · {detail.rental.startDate} → {detail.rental.endDate}</p>
        <div className="summary">
          <p>Tiền thuê: <strong>{money(detail.rental.rentalFee)}</strong></p>
          <p>Gia hạn ({detail.rental.extensionCount} lần): <strong>{money(detail.rental.extensionFee)}</strong></p>
          <p>Tiền cọc: <strong>{money(detail.rental.deposit)}</strong></p>
          <p>Phí trễ: <strong>{money(detail.rental.lateFee)}</strong></p>
          <p>Hư hỏng: <strong>{money(detail.rental.damageFee)}</strong></p>
          <p>Hoàn cọc: <strong>{money(detail.rental.refundAmount)}</strong></p>
          <p>Thu thêm: <strong>{money(detail.rental.extraCharge)}</strong></p>
          <p>Ngày trả: <strong>{detail.rental.returnedDate || "Chưa trả"}</strong></p>
        </div>
        <h4>Lịch sử gia hạn</h4>
        {detail.history.length === 0 ? <p>Chưa có bản ghi lịch sử. Các lần gia hạn có sẵn trong dữ liệu mẫu không có bản ghi chi tiết.</p> :
          <div className="table-scroll"><table><thead><tr><th>Ngày thực hiện</th><th>Hạn cũ</th><th>Hạn mới</th><th>Thêm ngày</th><th>Phí</th></tr></thead>
            <tbody>{detail.history.map(item => <tr key={item.id}><td>{item.createdAt}</td><td>{item.oldEndDate}</td><td>{item.newEndDate}</td><td>{item.addedDays}</td><td>{money(item.fee)}</td></tr>)}</tbody>
          </table></div>}
        <button className="secondary" onClick={() => setDetail(null)}>Đóng chi tiết</button>
      </section>}
      <section className="card">
        <h3>Báo cáo trả máy</h3>
        <form className="filter-row" onSubmit={loadReport}>
          <label>Từ ngày <input required type="date" value={reportDates.from} onChange={e => setReportDates({ ...reportDates, from: e.target.value })} /></label>
          <label>Đến ngày <input required type="date" value={reportDates.to} onChange={e => setReportDates({ ...reportDates, to: e.target.value })} /></label>
          <button>Xem báo cáo</button>
        </form>
        {report && <div className="summary" aria-live="polite">
          <p>Đã trả: <strong>{report.returnedCount} đơn</strong></p>
          <p>Trả trễ: <strong>{report.lateCount} đơn</strong></p>
          <p>Tỷ lệ trễ: <strong>{report.latePercentage}%</strong></p>
          <p>Doanh thu: <strong>{money(report.revenue)}</strong></p>
        </div>}
      </section>
    </div>
  );
}
