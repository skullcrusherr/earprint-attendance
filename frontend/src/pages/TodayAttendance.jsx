import { useEffect, useState } from "react";
import api from "../api/client";

export default function TodayAttendance() {
  const [attendance, setAttendance] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchTodayAttendance = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await api.get("/attendance/today");
      setAttendance(response.data);
    } catch (err) {
      console.error(err);
      setError("Failed to load today's attendance.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTodayAttendance();
  }, []);

  return (
    <div className="page">
      <div className="attendance-header">
        <div>
          <h1>Today's Attendance</h1>
          <p className="subtitle">
  Live attendance log for the current day, with confidence and recognition status.
</p>
        </div>

        <button className="primary-btn" onClick={fetchTodayAttendance}>
          Refresh
        </button>
      </div>

      {loading && <div className="empty-samples">Loading attendance...</div>}
      {error && <div className="error-box">{error}</div>}

      {!loading && !error && attendance.length === 0 && (
        <div className="empty-samples">No attendance records for today yet.</div>
      )}

      {!loading && !error && attendance.length > 0 && (
        <div className="attendance-table-wrapper">
          <table className="attendance-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Student ID</th>
                <th>Matched Name</th>
                <th>Time</th>
                <th>Confidence</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {attendance.map((item) => {
                const confidence =
                  typeof item.confidence === "number"
                    ? Math.min(Math.max(item.confidence, 0), 1)
                    : 0;

                return (
                  <tr key={item.id}>
                    <td>{item.id}</td>
                    <td>{item.student_id ?? "N/A"}</td>
                    <td>{item.matched_name || "Unknown"}</td>
                    <td>{item.attendance_time}</td>
                    <td>{(confidence * 100).toFixed(2)}%</td>
                    <td>
                      <span
                        className={`status-badge ${
                          item.status === "marked"
                            ? "status-marked"
                            : item.status === "already_marked"
                            ? "status-already"
                            : item.status === "review"
                            ? "status-review"
                            : "status-unknown"
                        }`}
                      >
                        {item.status}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}