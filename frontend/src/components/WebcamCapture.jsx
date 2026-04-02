import { useRef } from "react";
import Webcam from "react-webcam";

const videoConstraints = {
  width: 420,
  height: 320,
  facingMode: "user",
};

export default function WebcamCapture({ onCapture }) {
  const webcamRef = useRef(null);

  const capture = () => {
    const imageSrc = webcamRef.current?.getScreenshot();
    if (imageSrc) {
      onCapture(imageSrc);
    }
  };

  return (
    <div className="webcam-card">
      <div className="camera-instructions">
        Turn one side of your face to the camera and keep the ear centered.
      </div>

      <Webcam
        ref={webcamRef}
        audio={false}
        screenshotFormat="image/jpeg"
        videoConstraints={videoConstraints}
        className="webcam-view"
      />

      <button className="primary-btn" onClick={capture}>
        Capture Ear Sample
      </button>
    </div>
  );
}