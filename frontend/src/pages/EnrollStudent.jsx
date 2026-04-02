import { useState } from "react";
import api from "../api/client";
import WebcamCapture from "../components/WebcamCapture";
import SampleGrid from "../components/SampleGrid";

function dataURLtoFile(dataUrl, filename) {
  const arr = dataUrl.split(",");
  const mime = arr[0].match(/:(.*?);/)?.[1] || "image/jpeg";
  const bstr = atob(arr[1]);
  let n = bstr.length;
  const u8arr = new Uint8Array(n);

  while (n--) {
    u8arr[n] = bstr.charCodeAt(n);
  }

  return new File([u8arr], filename, { type: mime });
}

export default function EnrollStudent() {
  const [studentCode, setStudentCode] = useState("");
  const [fullName, setFullName] = useState("");
  const [department, setDepartment] = useState("");
  const [samples, setSamples] = useState([]);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const handleCapture = (imageSrc) => {
    const file = dataURLtoFile(imageSrc, `ear_sample_${Date.now()}.jpg`);

    setSamples((prev) => [
      ...prev,
      {
        preview: imageSrc,
        file,
      },
    ]);
  };

  const removeSample = (indexToRemove) => {
    setSamples((prev) => prev.filter((_, index) => index !== indexToRemove));
  };

  const handleEnroll = async () => {
    setError("");
    setResult(null);

    if (!studentCode || !fullName) {
      setError("Student code and full name are required.");
      return;
    }

    if (samples.length < 3) {
      setError("Capture at least 3 ear samples.");
      return;
    }

    try {
      setLoading(true);

      const studentResponse = await api.post("/students", {
        student_code: studentCode,
        full_name: fullName,
        department,
      });

      const studentId = studentResponse.data.id;

      const formData = new FormData();
      samples.forEach((sample) => {
        formData.append("files", sample.file);
      });

      const enrollResponse = await api.post(
        `/students/${studentId}/enroll-images`,
        formData,
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        }
      );

      setResult({
        student: studentResponse.data,
        enrollment: enrollResponse.data,
      });

      setStudentCode("");
      setFullName("");
      setDepartment("");
      setSamples([]);
    } catch (err) {
      console.error(err);
      setError(
        err?.response?.data?.detail ||
          "Enrollment failed. Check backend and try again."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <h1>Enroll Student</h1>
      <p className="subtitle">
  Register a student and collect multiple ear samples inside the AI lab console.
</p>

      <div className="enroll-layout">
        <div className="panel">
          <h2>Student Details</h2>

          <label>Student Code</label>
          <input
            type="text"
            value={studentCode}
            onChange={(e) => setStudentCode(e.target.value)}
            placeholder="STU001"
          />

          <label>Full Name</label>
          <input
            type="text"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            placeholder="Namith N"
          />

          <label>Department</label>
          <input
            type="text"
            value={department}
            onChange={(e) => setDepartment(e.target.value)}
            placeholder="AIML"
          />

          <WebcamCapture onCapture={handleCapture} />

          <button className="primary-btn enroll-btn" onClick={handleEnroll} disabled={loading}>
            {loading ? "Enrolling..." : "Create Student & Enroll Samples"}
          </button>

          {error && <div className="error-box">{error}</div>}

          {result && (
            <div className="success-box">
              <strong>Enrollment successful.</strong>
              <div>Student: {result.student.full_name}</div>
              <div>Student ID: {result.student.id}</div>
              <div>
                Samples saved: {result.enrollment.saved_files?.length || 0}
              </div>
            </div>
          )}
        </div>

        <div className="panel">
          <h2>Captured Samples</h2>
          <SampleGrid samples={samples} onRemove={removeSample} />
        </div>
      </div>
    </div>
  );
}