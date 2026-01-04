// camera_mark.js
const startMarkBtn = document.getElementById("startMarkBtn");
const stopMarkBtn = document.getElementById("stopMarkBtn");
const markVideo = document.getElementById("markVideo");
const markStatus = document.getElementById("markStatus");
const recognizedList = document.getElementById("recognizedList");
const emptyList = document.getElementById("emptyList");

let markStream = null;
let markInterval = null;
let recognizedIds = new Set();
let isPaused = false;
let lastRecognizedId = null;

startMarkBtn.addEventListener("click", async () => {
  startMarkBtn.disabled = true;
  stopMarkBtn.disabled = false;
  isPaused = false;
  lastRecognizedId = null;
  recognizedIds.clear();
  try {
    markStream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 } });
    markVideo.srcObject = markStream;
    await markVideo.play();
    markStatus.className = "status-message status-info mt-3";
    markStatus.innerText = "🔍 Scanning for faces...";
    markInterval = setInterval(captureAndRecognize, 1200);
  } catch (err) {
    alert("Camera error: " + err.message);
    startMarkBtn.disabled = false;
    stopMarkBtn.disabled = true;
  }
});

stopMarkBtn.addEventListener("click", () => {
  if (markInterval) clearInterval(markInterval);
  markInterval = null;
  if (markStream) markStream.getTracks().forEach(t => t.stop());
  markStream = null;
  startMarkBtn.disabled = false;
  stopMarkBtn.disabled = true;
  isPaused = false;
  markStatus.className = "status-message status-info mt-3";
  markStatus.innerText = "⏹️ Recognition stopped";
  if (recognizedList.children.length === 0 && emptyList) {
    emptyList.style.display = "block";
  }
});

async function captureAndRecognize() {
  // Don't capture if paused
  if (isPaused) {
    return;
  }
  
  const canvas = document.createElement("canvas");
  canvas.width = markVideo.videoWidth || 640;
  canvas.height = markVideo.videoHeight || 480;
  const ctx = canvas.getContext("2d");
  ctx.drawImage(markVideo, 0, 0, canvas.width, canvas.height);
  const blob = await new Promise(r => canvas.toBlob(r, "image/jpeg", 0.85));
  const fd = new FormData();
  fd.append("image", blob, "snap.jpg");
  try {
    const res = await fetch("/recognize_face", { method: "POST", body: fd });
    const j = await res.json();
    if (j.recognized) {
      // Check if attendance was already marked
      if (j.already_marked) {
        markStatus.className = "status-message status-warning mt-3";
        markStatus.innerText = `⚠️ ${j.name} - Attendance already marked today!`;
        
        // Pause recognition for 3 seconds to show the message
        isPaused = true;
        if (markInterval) clearInterval(markInterval);
        
        // Show in list if not already shown
        if (!recognizedIds.has(j.student_id)) {
          recognizedIds.add(j.student_id);
          const li = document.createElement("li");
          li.className = "list-group-item";
          li.style.backgroundColor = "#fff3cd";
          li.innerHTML = `<strong>${j.name}</strong> - Already Marked<br><small class="text-muted">${new Date().toLocaleTimeString()}</small>`;
          recognizedList.prepend(li);
          if (emptyList) emptyList.style.display = "none";
        }
        
        // Resume after 3 seconds
        setTimeout(() => {
          isPaused = false;
          if (markStream && markVideo.srcObject) {
            markInterval = setInterval(captureAndRecognize, 1200);
          }
        }, 3000);
      } else {
        // New attendance marked
        markStatus.className = "status-message status-success mt-3";
        markStatus.innerText = `✅ ${j.name} - Attendance marked successfully!`;
        
        // Pause recognition for 3 seconds after marking
        isPaused = true;
        if (markInterval) clearInterval(markInterval);
        
        // Add to recognized list
        if (!recognizedIds.has(j.student_id)) {
          recognizedIds.add(j.student_id);
          lastRecognizedId = j.student_id;
          const li = document.createElement("li");
          li.className = "list-group-item";
          li.style.backgroundColor = "#d1fae5";
          li.innerHTML = `<strong>${j.name}</strong><br><small class="text-muted">${new Date().toLocaleTimeString()}</small>`;
          recognizedList.prepend(li);
          if (emptyList) emptyList.style.display = "none";
        }
        
        // Resume after 3 seconds
        setTimeout(() => {
          isPaused = false;
          if (markStream && markVideo.srcObject) {
            markStatus.className = "status-message status-info mt-3";
            markStatus.innerText = "🔍 Scanning for faces...";
            markInterval = setInterval(captureAndRecognize, 1200);
          }
        }, 3000);
      }
    } else {
      markStatus.className = "status-message status-warning mt-3";
      if (j.error) markStatus.innerText = `⚠️ Not recognized: ${j.error}`;
      else markStatus.innerText = `⚠️ No face detected or not recognized`;
    }
  } catch (err) {
    console.error(err);
    markStatus.className = "status-message status-warning mt-3";
    markStatus.innerText = "⚠️ Error recognizing face";
  }
}
