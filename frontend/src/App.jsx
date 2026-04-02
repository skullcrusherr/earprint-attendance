import { Link, Route, Routes } from "react-router-dom";
import EnrollStudent from "./pages/EnrollStudent";
import RecognizeAttendance from "./pages/RecognizeAttendance";
import TodayAttendance from "./pages/TodayAttendance";

function Home() {
  return (
    <div className="page">
      <h1>Ear Biometric Attendance</h1>
      <p className="subtitle">
        AI-powered recognition console for enrollment, live attendance, and tracking.
      </p>

      <div className="card-grid">
        <Link to="/enroll" className="card-link">
          <div className="card">
            <h2>Enroll Student</h2>
            <p>
              Register new identities and build ear samples through webcam capture.
            </p>
          </div>
        </Link>

        <Link to="/recognize" className="card-link">
          <div className="card">
            <h2>Recognize Attendance</h2>
            <p>
              Capture or upload a sample and run real-time biometric recognition.
            </p>
          </div>
        </Link>

        <Link to="/today-attendance" className="card-link">
          <div className="card">
            <h2>Today's Attendance</h2>
            <p>
              Inspect the day’s attendance log with confidence and recognition status.
            </p>
          </div>
        </Link>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <div>
      <nav className="navbar">
        <div className="nav-brand">Ear Attendance</div>
        <div className="nav-links">
          <Link to="/">Home</Link>
          <Link to="/enroll">Enroll</Link>
          <Link to="/recognize">Recognize</Link>
          <Link to="/today-attendance">Today</Link>
        </div>
      </nav>

      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/enroll" element={<EnrollStudent />} />
        <Route path="/recognize" element={<RecognizeAttendance />} />
        <Route path="/today-attendance" element={<TodayAttendance />} />
      </Routes>
    </div>
  );
}