import { useState } from "react";
import api from "../api/client";
import WebcamCapture from "../components/WebcamCapture";
import RecognitionResultCard from "../components/RecognitionResultCard";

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

export default function RecognizeAttendance() {
  const [capturedImage, setCapturedImage] = useState(null);
  const [uploadedFile, setUploadedFile] = useState(null);
  const [uploadedPreview, setUploadedPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleCapture = (imageSrc) => {
    setCapturedImage(imageSrc);
    setUploadedFile(null);
    setUploadedPreview(null);
    setResult(null);
    setError("");
  };

  const handleFileChange = (event) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setUploadedFile(file);
    setUploadedPreview(URL.createObjectURL(file));
    setCapturedImage(null);
    setResult(null);
    setError("");
  };

  const clearSelectedImage = () => {
    setCapturedImage(null);
    setUploadedFile(null);
    setUploadedPreview(null);
    setResult(null);
    setError("");
  };

  const handleRecognize = async () => {
    if (!capturedImage && !uploadedFile) {
      setError("Capture or upload an ear image first.");
      return;
    }

    try {
      setLoading(true);
      setError("");
      setResult(null);

      let fileToSend;

      if (uploadedFile) {
        fileToSend = uploadedFile;
      } else {
        fileToSend = dataURLtoFile(
          capturedImage,
          `attendance_${Date.now()}.jpg`
        );
      }

      const formData = new FormData();
      formData.append("file", fileToSend);

      const response = await api.post("/attendance/recognize", formData, {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      });

      setResult(response.data);
    } catch (err) {
      console.error(err);
      const detail = err?.response?.data?.detail;

      if (Array.isArray(detail)) {
        setError(detail.map((d) => d.msg).join(", "));
      } else if (typeof detail === "string") {
        setError(detail);
      } else {
        setError("Recognition failed. Check backend and try again.");
      }
    } finally {
      setLoading(false);
    }
  };

  const previewImage = uploadedPreview || capturedImage;

  return (
    <div className="page">
      <h1>Recognize Attendance</h1>
      <p className="subtitle">
        Capture or upload one ear image and let the recognizer do its detective work.
      </p>

      <div className="recognize-layout">
        <div className="panel">
          <h2>Live Capture</h2>

          <WebcamCapture onCapture={handleCapture} />

          <div className="upload-box">
            <h3>Or Upload Image</h3>
            <input
              type="file"
              accept="image/*"
              onChange={handleFileChange}
            />
          </div>

          {previewImage && (
            <div className="captured-preview-block">
              <h3>Selected Image</h3>
              <img
                src={previewImage}
                alt="Selected ear"
                className="recognition-preview-image"
              />
              <button className="danger-btn" onClick={clearSelectedImage}>
                Clear Image
              </button>
            </div>
          )}

          <button
            className="primary-btn enroll-btn"
            onClick={handleRecognize}
            disabled={loading}
          >
            {loading ? "Recognizing..." : "Recognize Attendance"}
          </button>

          {error && <div className="error-box">{error}</div>}
        </div>

        <div className="panel">
          <RecognitionResultCard result={result} />
          {!result && !error && (
            <div className="empty-samples">
              No recognition result yet. Capture or upload an image and click recognize.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}