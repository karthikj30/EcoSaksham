/**
 * EcoSaksham — Main JavaScript
 * Features:
 *  - Voice recording (MediaRecorder API)
 *  - Image preview
 *  - Geolocation
 *  - Voice Assistant (Web Speech API)
 *  - TTS (Web Speech Synthesis + server stub)
 *  - Notification badge management
 *  - Misc UI helpers
 */

'use strict';

/* ══════════════════════════════════
   1. IMAGE PREVIEW
══════════════════════════════════ */
function previewImage(input) {
  const preview  = document.getElementById('imagePreview');
  const previewImg = document.getElementById('previewImg');
  if (input.files && input.files[0]) {
    const reader = new FileReader();
    reader.onload = (e) => {
      previewImg.src = e.target.result;
      preview.style.display = 'block';
    };
    reader.readAsDataURL(input.files[0]);
  } else {
    preview.style.display = 'none';
  }
}

/* ══════════════════════════════════
   2. GEOLOCATION
══════════════════════════════════ */
function detectLocation() {
  const display = document.getElementById('locationDisplay');
  const latInp  = document.getElementById('latInput');
  const lonInp  = document.getElementById('lonInput');

  if (!navigator.geolocation) {
    display.value = 'Geolocation not supported';
    return;
  }
  display.value = 'Detecting…';
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      const lat = pos.coords.latitude.toFixed(5);
      const lon = pos.coords.longitude.toFixed(5);
      display.value = `${lat}, ${lon}`;
      if (latInp) latInp.value = lat;
      if (lonInp) lonInp.value = lon;
      // Reverse geocode via Nominatim (free, no API key)
      fetch(`https://nominatim.openstreetmap.org/reverse?lat=${lat}&lon=${lon}&format=json`)
        .then(r => r.json())
        .then(data => {
          if (data && data.address) {
            const addr = data.display_name.split(',').slice(0, 3).join(', ');
            display.value = addr;
          }
        })
        .catch(() => {}); // silent fail
    },
    (err) => {
      display.value = 'Unable to detect location';
    }
  );
}

/* ══════════════════════════════════
   3. VOICE RECORDING (Resident Complaint)
══════════════════════════════════ */
let mediaRecorder    = null;
let audioChunks      = [];
let recordingTimer   = null;
let recordingSeconds = 0;
let isRecording      = false;

async function toggleRecording() {
  if (!isRecording) {
    await startRecording();
  } else {
    stopRecording();
  }
}

async function startRecording() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder = new MediaRecorder(stream);
    audioChunks   = [];

    mediaRecorder.ondataavailable = (e) => {
      if (e.data.size > 0) audioChunks.push(e.data);
    };

    mediaRecorder.onstop = () => {
      const blob     = new Blob(audioChunks, { type: 'audio/webm' });
      const audioURL = URL.createObjectURL(blob);
      const playback = document.getElementById('voicePlayback');
      if (playback) {
        playback.src = audioURL;
        playback.style.display = 'block';
      }
      // Save blob as file input via DataTransfer
      const file = new File([blob], 'voice_complaint.webm', { type: 'audio/webm' });
      const dt   = new DataTransfer();
      dt.items.add(file);
      const voiceInput = document.getElementById('voiceUpload');
      if (voiceInput) voiceInput.files = dt.files;

      stream.getTracks().forEach(t => t.stop());
    };

    mediaRecorder.start(100);
    isRecording = true;
    recordingSeconds = 0;

    const btn    = document.getElementById('recBtn');
    const status = document.getElementById('recStatus');
    const timer  = document.getElementById('recTimer');

    if (btn)    { btn.classList.add('recording-active'); btn.innerHTML = '<i class="bi bi-stop-fill me-1"></i>Stop'; }
    if (status) status.innerText = 'Recording…';
    if (timer)  { timer.style.display = 'inline'; }

    recordingTimer = setInterval(() => {
      recordingSeconds++;
      const m = String(Math.floor(recordingSeconds / 60)).padStart(2, '0');
      const s = String(recordingSeconds % 60).padStart(2, '0');
      if (timer) timer.innerText = `${m}:${s}`;
      if (recordingSeconds >= 120) stopRecording(); // 2 min max
    }, 1000);

  } catch (err) {
    alert('Microphone access denied. Please allow microphone access.');
  }
}

function stopRecording() {
  if (mediaRecorder && mediaRecorder.state !== 'inactive') {
    mediaRecorder.stop();
  }
  clearInterval(recordingTimer);
  isRecording = false;

  const btn    = document.getElementById('recBtn');
  const status = document.getElementById('recStatus');
  const timer  = document.getElementById('recTimer');

  if (btn)    { btn.classList.remove('recording-active'); btn.innerHTML = '<i class="bi bi-mic-fill me-1"></i>Record'; }
  if (status) status.innerText = 'Recording saved.';
  if (timer)  timer.style.display = 'none';
}

/* ══════════════════════════════════
   4. BMC VOICE RECORDING (Respond Modal)
══════════════════════════════════ */
let bmcMediaRecorder    = null;
let bmcAudioChunks      = [];
let bmcRecordingTimer   = null;
let bmcRecordingSeconds = 0;
let bmcIsRecording      = false;

async function toggleBMCRecording() {
  if (!bmcIsRecording) {
    await startBMCRecording();
  } else {
    stopBMCRecording();
  }
}

async function startBMCRecording() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    bmcMediaRecorder = new MediaRecorder(stream);
    bmcAudioChunks   = [];

    bmcMediaRecorder.ondataavailable = (e) => {
      if (e.data.size > 0) bmcAudioChunks.push(e.data);
    };

    bmcMediaRecorder.onstop = () => {
      const blob     = new Blob(bmcAudioChunks, { type: 'audio/webm' });
      const audioURL = URL.createObjectURL(blob);
      const playback = document.getElementById('bmcVoicePlayback');
      if (playback) {
        playback.src = audioURL;
        playback.style.display = 'block';
      }
      // Inject as file
      const file = new File([blob], 'bmc_response.webm', { type: 'audio/webm' });
      const dt   = new DataTransfer();
      dt.items.add(file);
      const mediaInput = document.getElementById('bmcMediaUpload');
      if (mediaInput) mediaInput.files = dt.files;

      stream.getTracks().forEach(t => t.stop());
    };

    bmcMediaRecorder.start(100);
    bmcIsRecording      = true;
    bmcRecordingSeconds = 0;

    const btn    = document.getElementById('bmcRecBtn');
    const status = document.getElementById('bmcRecStatus');
    const timer  = document.getElementById('bmcRecTimer');

    if (btn)    { btn.classList.add('recording-active'); btn.innerHTML = '<i class="bi bi-stop-fill me-1"></i>Stop'; }
    if (status) status.innerText = 'Recording…';
    if (timer)  timer.style.display = 'inline';

    bmcRecordingTimer = setInterval(() => {
      bmcRecordingSeconds++;
      const m = String(Math.floor(bmcRecordingSeconds / 60)).padStart(2, '0');
      const s = String(bmcRecordingSeconds % 60).padStart(2, '0');
      if (timer) timer.innerText = `${m}:${s}`;
      if (bmcRecordingSeconds >= 180) stopBMCRecording();
    }, 1000);

  } catch (err) {
    alert('Microphone access denied.');
  }
}

function stopBMCRecording() {
  if (bmcMediaRecorder && bmcMediaRecorder.state !== 'inactive') {
    bmcMediaRecorder.stop();
  }
  clearInterval(bmcRecordingTimer);
  bmcIsRecording = false;

  const btn    = document.getElementById('bmcRecBtn');
  const status = document.getElementById('bmcRecStatus');
  const timer  = document.getElementById('bmcRecTimer');

  if (btn)    { btn.classList.remove('recording-active'); btn.innerHTML = '<i class="bi bi-mic-fill me-1"></i>Record'; }
  if (status) status.innerText = 'Recording saved.';
  if (timer)  timer.style.display = 'none';
}

/* ══════════════════════════════════
   5. VOICE ASSISTANT (Web Speech API)
══════════════════════════════════ */
let recognition = null;

function startVoiceQuery() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    alert('Voice recognition is not supported in this browser. Try Chrome or Edge.');
    return;
  }

  recognition = new SpeechRecognition();
  recognition.lang        = document.getElementById('vaLang')?.value || 'en-IN';
  recognition.interimResults = true;
  recognition.continuous  = false;
  recognition.maxAlternatives = 1;

  const transcript = document.getElementById('vaTranscript');
  const answer     = document.getElementById('vaAnswer');
  const startBtn   = document.getElementById('vaBtnStart');
  const stopBtn    = document.getElementById('vaBtnStop');
  const ripple     = document.getElementById('vaRipple');

  if (transcript) { transcript.innerText = ''; transcript.style.display = 'block'; }
  if (answer)     { answer.style.display = 'none'; }
  if (startBtn)   startBtn.classList.add('d-none');
  if (stopBtn)    stopBtn.classList.remove('d-none');
  if (ripple)     ripple.classList.add('active');

  recognition.onresult = (event) => {
    const text = Array.from(event.results)
      .map(r => r[0].transcript)
      .join('');
    if (transcript) transcript.innerText = `"${text}"`;

    if (event.results[0].isFinal) {
      queryVoiceAssistant(text);
    }
  };

  recognition.onerror = (e) => {
    if (transcript) transcript.innerText = `Error: ${e.error}. Please try again.`;
    resetVoiceUI();
  };

  recognition.onend = () => resetVoiceUI();

  recognition.start();
}

function stopVoiceQuery() {
  if (recognition) recognition.stop();
  resetVoiceUI();
}

function resetVoiceUI() {
  const startBtn = document.getElementById('vaBtnStart');
  const stopBtn  = document.getElementById('vaBtnStop');
  const ripple   = document.getElementById('vaRipple');
  if (startBtn) startBtn.classList.remove('d-none');
  if (stopBtn)  stopBtn.classList.add('d-none');
  if (ripple)   ripple.classList.remove('active');
}

function queryVoiceAssistant(query) {
  fetch('/api/voice-assistant', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query })
  })
    .then(r => r.json())
    .then(data => {
      const answer = document.getElementById('vaAnswer');
      if (answer) {
        answer.innerHTML = `<i class="bi bi-robot me-2 text-success"></i>${data.answer}`;
        answer.style.display = 'block';
      }
      speakText(data.answer);
    })
    .catch(() => {});
}

/* ══════════════════════════════════
   6. TEXT-TO-SPEECH (Web Speech Synthesis)
══════════════════════════════════ */
function speakText(text, lang) {
  if (!window.speechSynthesis) return;
  window.speechSynthesis.cancel(); // cancel any ongoing

  const selectedLang = lang || document.getElementById('ttsLang')?.value || 'en';
  const utterance    = new SpeechSynthesisUtterance(text);
  utterance.lang     = selectedLang;
  utterance.rate     = 0.9;
  utterance.pitch    = 1;

  // Use server TTS stub for non-English languages (placeholder for IndicTTS etc.)
  if (selectedLang !== 'en') {
    fetch('/api/tts', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, lang: selectedLang })
    }).catch(() => {});
  }

  window.speechSynthesis.speak(utterance);
}

/* ══════════════════════════════════
   7. VOICE COMPLAINT (Quick Action)
══════════════════════════════════ */
function startVoiceComplaint() {
  const modal = document.getElementById('complaintModal');
  if (modal) {
    new bootstrap.Modal(modal).show();
    setTimeout(() => {
      const recBtn = document.getElementById('recBtn');
      if (recBtn) recBtn.click();
    }, 500);
  }
}

/* ══════════════════════════════════
   8. NOTIFICATIONS
══════════════════════════════════ */
function markAllRead() {
  fetch('/notifications/read', {
    method: 'POST',
    headers: { 'X-Requested-With': 'XMLHttpRequest' }
  })
    .then(() => {
      document.querySelectorAll('.notif-unread').forEach(el => el.classList.remove('notif-unread'));
      const badge = document.getElementById('notifCount');
      if (badge) badge.style.display = 'none';
    })
    .catch(() => {});
}

/* ══════════════════════════════════
   9. AUTO-DISMISS FLASH ALERTS
══════════════════════════════════ */
document.addEventListener('DOMContentLoaded', () => {
  setTimeout(() => {
    document.querySelectorAll('#flashArea .alert').forEach(el => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(el);
      bsAlert.close();
    });
  }, 4000);
});

/* ══════════════════════════════════
   10. PWA INSTALL PROMPT
══════════════════════════════════ */
let deferredPrompt = null;

window.addEventListener('beforeinstallprompt', (e) => {
  e.preventDefault();
  deferredPrompt = e;

  // Show install banner after 3s
  setTimeout(() => {
    const banner = document.createElement('div');
    banner.id         = 'pwa-banner';
    banner.className  = 'pwa-install-banner alert alert-success d-flex align-items-center gap-3 m-3 rounded-3 shadow';
    banner.innerHTML  = `
      <i class="bi bi-download fs-4"></i>
      <div class="flex-grow-1">
        <strong>Install EcoSaksham App</strong>
        <br><small>Get the app for faster access and offline features</small>
      </div>
      <button class="btn btn-sm btn-success rounded-pill" onclick="installPWA()">Install</button>
      <button class="btn btn-sm btn-outline-secondary rounded-pill" onclick="document.getElementById('pwa-banner').remove()">×</button>
    `;
    document.body.prepend(banner);
  }, 3000);
});

function installPWA() {
  if (deferredPrompt) {
    deferredPrompt.prompt();
    deferredPrompt.userChoice.then(() => {
      deferredPrompt = null;
      const banner = document.getElementById('pwa-banner');
      if (banner) banner.remove();
    });
  }
}

/* ══════════════════════════════════
   11. LEADERBOARD ANIMATION
══════════════════════════════════ */
document.addEventListener('DOMContentLoaded', () => {
  const items = document.querySelectorAll('.lb-item');
  items.forEach((item, i) => {
    item.style.opacity  = '0';
    item.style.transform = 'translateX(-20px)';
    setTimeout(() => {
      item.style.transition = 'all 0.4s ease';
      item.style.opacity    = '1';
      item.style.transform  = 'translateX(0)';
    }, i * 80);
  });
});

/* ══════════════════════════════════
   12. CONFIRM BEFORE RESOLVE
══════════════════════════════════ */
document.addEventListener('change', (e) => {
  if (e.target.name === 'status' && e.target.value === 'resolved') {
    if (!confirm('Mark this complaint as Resolved? The resident will be notified and awarded bonus points.')) {
      e.target.value = 'in_progress';
    }
  }
});

/* ══════════════════════════════════
   13. ANDROID FORM KEY + TOUCH HELPERS
══════════════════════════════════ */
document.addEventListener('DOMContentLoaded', () => {
  const complaintModal = document.getElementById('complaintModal');
  if (!complaintModal) return;

  complaintModal.addEventListener('shown.bs.modal', () => {
    const titleInput = complaintModal.querySelector('input[name="title"]');
    if (titleInput) titleInput.focus();
  });

  const complaintForm = complaintModal.querySelector('form[action="/complaint/new"]');
  if (!complaintForm) return;

  complaintForm.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter') return;
    const target = e.target;
    if (!(target instanceof HTMLElement)) return;
    if (target.tagName === 'TEXTAREA') return;

    e.preventDefault();
    const fields = Array.from(
      complaintForm.querySelectorAll('input, select, textarea, button')
    ).filter((el) => {
      if (!(el instanceof HTMLElement)) return false;
      if (el.hasAttribute('disabled')) return false;
      const hidden = el.getAttribute('type') === 'hidden';
      return !hidden && el.offsetParent !== null;
    });

    const currentIndex = fields.indexOf(target);
    const next = fields[currentIndex + 1];
    if (next && next instanceof HTMLElement) {
      next.focus();
      if (typeof next.scrollIntoView === 'function') {
        next.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    } else {
      complaintForm.requestSubmit();
    }
  });

  ['imageUpload', 'voiceUpload'].forEach((id) => {
    const input = document.getElementById(id);
    if (!input) return;

    ['focus', 'click'].forEach((eventName) => {
      input.addEventListener(eventName, () => {
        if (typeof input.scrollIntoView === 'function') {
          input.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
      });
    });
  });
});
