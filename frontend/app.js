/**
 * QoE Companion App - Multi-Participant Mode
 * 
 * This frontend connects to the QoE monitoring server to provide real-time
 * quality assessment for multi-participant video calls. It displays all
 * participants in a grid view and performs fairness analysis.
 */

const PARTICIPANT_ID = "user_1"; // This frontend represents user_1 (host)
const ws = new WebSocket("ws://127.0.0.1:8000/ws");

// Single participant elements (for user_1)
const qoeText = document.getElementById("qoe");
const qoeLabelBadge = document.getElementById("qoeLabel");
const bandwidthEl = document.getElementById("bandwidth");
const latencyEl = document.getElementById("latency");
const statusText = document.getElementById("status");
const qoeChartCanvas = document.getElementById("qoeChart");

// QoE Companion panel elements
const alertsContainer = document.getElementById("alertsContainer");
const sessionAvgQoe = document.getElementById("sessionAvgQoe");
const sessionMinQoe = document.getElementById("sessionMinQoe");
const sessionPoorDuration = document.getElementById("sessionPoorDuration");
const sessionDuration = document.getElementById("sessionDuration");

// Multi-participant elements
const participantsGrid = document.getElementById("participantsGrid");
const bestUserEl = document.getElementById("bestUser");
const worstUserEl = document.getElementById("worstUser");
const qoeVarianceEl = document.getElementById("qoeVariance");
const qoeMeanEl = document.getElementById("qoeMean");
const imbalanceAlert = document.getElementById("imbalanceAlert");
const imbalanceMessage = document.getElementById("imbalanceMessage");

let stream = null;
let videoElement = null;

// QoE history for real-time chart
let qoeChart = null;
const maxHistoryPoints = 60; // roughly last 60 samples

// Participant data cache
let participantsData = {};

function initQoEChart() {
  if (!qoeChartCanvas || typeof Chart === "undefined") return;

  const ctx = qoeChartCanvas.getContext("2d");

  qoeChart = new Chart(ctx, {
    type: "line",
    data: {
      labels: [],
      datasets: [
        {
          label: "QoE",
          data: [],
          borderColor: "#38bdf8",
          backgroundColor: "rgba(56, 189, 248, 0.15)",
          borderWidth: 2,
          tension: 0.35,
          pointRadius: 0,
          fill: true,
        },
      ],
    },
    options: {
      animation: false,
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: {
          grid: {
            color: "rgba(148, 163, 184, 0.2)",
          },
          ticks: {
            color: "rgba(148, 163, 184, 0.9)",
            maxTicksLimit: 5,
            font: {
              size: 10,
            },
          },
        },
        y: {
          min: 1,
          max: 5,
          grid: {
            color: "rgba(148, 163, 184, 0.2)",
          },
          ticks: {
            color: "rgba(148, 163, 184, 0.9)",
            stepSize: 1,
            font: {
              size: 10,
            },
          },
        },
      },
      plugins: {
        legend: {
          display: false,
        },
        tooltip: {
          mode: "index",
          intersect: false,
          backgroundColor: "rgba(15, 23, 42, 0.95)",
          borderColor: "rgba(148, 163, 184, 0.6)",
          borderWidth: 1,
          titleColor: "#e5e7eb",
          bodyColor: "#e5e7eb",
          displayColors: false,
        },
      },
      elements: {
        line: {
          borderJoinStyle: "round",
        },
      },
    },
  });
}

initQoEChart();

// Request webcam access
async function startWebcam() {
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      video: {
        width: { ideal: 640 },
        height: { ideal: 480 },
      },
    });
    
    // Create a video element to capture frames from
    videoElement = document.createElement("video");
    videoElement.srcObject = stream;
    videoElement.play();
    
    // Start sending frames once video is playing
    videoElement.onloadedmetadata = () => {
      sendFrames();
    };

    console.log("✅ Webcam access granted");
  } catch (error) {
    console.error("❌ Error accessing webcam:", error);
    statusText.textContent = "● Media access denied";
    statusText.style.color = "#ef4444";
  }
}

// Capture and send frames
function sendFrames() {
  const canvas = document.createElement("canvas");
  canvas.width = videoElement.videoWidth;
  canvas.height = videoElement.videoHeight;
  const ctx = canvas.getContext("2d");
  
  function captureFrame() {
    if (videoElement.readyState === videoElement.HAVE_ENOUGH_DATA) {
      ctx.drawImage(videoElement, 0, 0);
      
      // Convert to blob and send as base64 with participant_id
      canvas.toBlob((blob) => {
        if (ws.readyState === WebSocket.OPEN) {
          blob.arrayBuffer().then(buffer => {
            // Convert to base64
            const base64 = btoa(String.fromCharCode(...new Uint8Array(buffer)));
            
            // Send as JSON with participant_id (multi-participant mode)
            const message = {
              participant_id: PARTICIPANT_ID,
              frame: base64
            };
            ws.send(JSON.stringify(message));
          });
        }
      }, "image/jpeg", 0.7);
    }
    
    // Continue capturing at ~20 FPS
    setTimeout(captureFrame, 50);
  }
  
  captureFrame();
}

// Store participant video elements for updating
const participantVideoElements = {};

// Display participant grid
function displayParticipantsGrid(participants) {
  if (!participantsGrid) return;
  
  // Create or update panels for each participant
  Object.entries(participants).forEach(([participantId, data]) => {
    let panel = document.getElementById(`participant-${participantId}`);
    
    // Create new panel if it doesn't exist
    if (!panel) {
      panel = document.createElement("div");
      panel.className = "participant-panel";
      panel.id = `participant-${participantId}`;
      participantsGrid.appendChild(panel);
    }
    
    // Determine badge color based on label
    let badgeClass = "badge-poor";
    if (data.label === "Excellent") badgeClass = "badge-excellent";
    else if (data.label === "Good") badgeClass = "badge-good";
    else if (data.label === "Fair") badgeClass = "badge-fair";
    
    // Determine QoE text color
    let qoeColor = "#ef4444";
    if (data.qoe >= 3.5) qoeColor = "#22c55e";
    else if (data.qoe >= 2.5) qoeColor = "#facc15";
    
    // Update panel content
    const hasFrame = data.frame ? "block" : "none";
    const placeholderText = participantId === PARTICIPANT_ID ? "Your Feed" : "Waiting for feed...";
    
    panel.innerHTML = `
      <div class="participant-header">
        <span class="participant-name">${participantId}</span>
        <span class="qoe-label-badge ${badgeClass}">${data.label}</span>
      </div>
      <div class="participant-video">
        <img id="participant-video-${participantId}" class="participant-video-img" alt="${participantId} video feed" style="display: ${hasFrame};" ${data.frame ? `src="data:image/jpeg;base64,${data.frame}"` : ''} />
        ${!data.frame ? `<div class="participant-placeholder"><span class="participant-placeholder-text">${placeholderText}</span></div>` : ''}
      </div>
      <div class="participant-metrics">
        <div class="participant-metric">
          <span class="participant-metric-label">QoE</span>
          <span class="participant-metric-value" style="color: ${qoeColor}">${data.qoe.toFixed(2)}</span>
        </div>
        <div class="participant-metric">
          <span class="participant-metric-label">Bandwidth</span>
          <span class="participant-metric-value">${data.bandwidth.toFixed(1)} Mbps</span>
        </div>
        <div class="participant-metric">
          <span class="participant-metric-label">Latency</span>
          <span class="participant-metric-value">${data.latency.toFixed(0)} ms</span>
        </div>
      </div>
    `;
    
    // Store reference to video element
    const videoEl = document.getElementById(`participant-video-${participantId}`);
    if (videoEl) {
      participantVideoElements[participantId] = videoEl;
    }
  });
  
  // Remove panels for participants that are no longer active
  const activeIds = Object.keys(participants);
  const allPanels = participantsGrid.querySelectorAll(".participant-panel");
  allPanels.forEach(panel => {
    const panelId = panel.id.replace("participant-", "");
    if (!activeIds.includes(panelId)) {
      panel.remove();
      delete participantVideoElements[panelId];
    }
  });
}

// Update comparison panel
function updateComparisonPanel(comparison) {
  if (!comparison) return;
  
  if (bestUserEl) {
    if (comparison.best_user) {
      const qoeValue = participantsData[comparison.best_user]?.qoe || comparison.qoe_mean;
      bestUserEl.textContent = `${comparison.best_user} (${qoeValue.toFixed(2)})`;
    } else {
      bestUserEl.textContent = "--";
    }
  }
  
  if (worstUserEl) {
    worstUserEl.textContent = comparison.worst_user 
      ? `${comparison.worst_user}` 
      : "--";
  }
  
  if (qoeVarianceEl) {
    qoeVarianceEl.textContent = comparison.qoe_variance !== undefined 
      ? comparison.qoe_variance.toFixed(2) 
      : "0.00";
    // Color-code variance
    if (comparison.qoe_variance > 1.5) {
      qoeVarianceEl.style.color = "#ef4444";
    } else if (comparison.qoe_variance > 1.0) {
      qoeVarianceEl.style.color = "#facc15";
    } else {
      qoeVarianceEl.style.color = "#22c55e";
    }
  }
  
  if (qoeMeanEl) {
    qoeMeanEl.textContent = comparison.qoe_mean !== undefined 
      ? comparison.qoe_mean.toFixed(2) 
      : "--";
  }
  
  // Show imbalance alert if detected
  if (imbalanceAlert && imbalanceMessage) {
    if (comparison.imbalance_detected) {
      imbalanceAlert.style.display = "flex";
      imbalanceMessage.textContent = comparison.imbalance_message || "QoE imbalance detected across participants";
    } else {
      imbalanceAlert.style.display = "none";
    }
  }
}

// Display alerts in the UI
function displayAlerts(alerts) {
  if (!alertsContainer) return;
  
  if (alerts.length === 0) {
    alertsContainer.innerHTML = '<div class="alert-item alert-none">No active alerts</div>';
    return;
  }
  
  alertsContainer.innerHTML = alerts.map(alert => {
    const severityClass = alert.severity === "error" ? "alert-error" : "alert-warning";
    return `
      <div class="alert-item ${severityClass}">
        <span class="alert-icon">${alert.severity === "error" ? "⚠️" : "ℹ️"}</span>
        <span class="alert-message">${alert.message}</span>
      </div>
    `;
  }).join("");
}

// Update session statistics display
function updateSessionStats(stats) {
  if (sessionAvgQoe) {
    sessionAvgQoe.textContent = stats.average_qoe.toFixed(2);
  }
  if (sessionMinQoe) {
    sessionMinQoe.textContent = stats.min_qoe.toFixed(2);
  }
  if (sessionPoorDuration) {
    const minutes = Math.floor(stats.poor_quality_duration / 60);
    const seconds = Math.floor(stats.poor_quality_duration % 60);
    sessionPoorDuration.textContent = `${minutes}m ${seconds}s`;
  }
  if (sessionDuration) {
    const minutes = Math.floor(stats.session_duration / 60);
    const seconds = Math.floor(stats.session_duration % 60);
    sessionDuration.textContent = `${minutes}m ${seconds}s`;
  }
}

ws.onopen = () => {
  console.log("Connected to QoE Companion server");
  statusText.textContent = "● Connected";
  statusText.style.color = "#22c55e";
  startWebcam();
};

ws.onclose = () => {
  statusText.textContent = "● Disconnected";
  statusText.style.color = "#ef4444";
  if (stream) {
    stream.getTracks().forEach(track => track.stop());
  }
};

ws.onerror = (error) => {
  console.error("WebSocket error:", error);
  statusText.textContent = "● Connection error";
  statusText.style.color = "#ef4444";
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);

  // Handle multi-participant mode
  if (data.mode === "multi_participant" && data.participants) {
    participantsData = data.participants;
    
    // Display all participants in grid first
    displayParticipantsGrid(data.participants);
    
    // Update video frames for all participants (after grid is created)
    Object.entries(data.participants).forEach(([pid, pdata]) => {
      if (pdata.frame) {
        const videoEl = participantVideoElements[pid] || document.getElementById(`participant-video-${pid}`);
        if (videoEl) {
          videoEl.src = `data:image/jpeg;base64,${pdata.frame}`;
          videoEl.style.display = "block";
          // Remove placeholder if exists
          const placeholder = videoEl.parentElement.querySelector(".participant-placeholder");
          if (placeholder) placeholder.remove();
        }
      }
    });
    
    // Update comparison panel
    if (data.comparison) {
      updateComparisonPanel(data.comparison);
    }
    
    // Update local participant (user_1) display
    if (PARTICIPANT_ID in data.participants) {
      const localData = data.participants[PARTICIPANT_ID];
      
      // Update QoE display
      if (qoeText) qoeText.textContent = localData.qoe.toFixed(2);
      
      // Update QoE label badge
      if (qoeLabelBadge && localData.label) {
        qoeLabelBadge.textContent = localData.label;
        qoeLabelBadge.className = "qoe-label-badge";
        if (localData.label === "Excellent") {
          qoeLabelBadge.classList.add("badge-excellent");
        } else if (localData.label === "Good") {
          qoeLabelBadge.classList.add("badge-good");
        } else if (localData.label === "Fair") {
          qoeLabelBadge.classList.add("badge-fair");
        } else {
          qoeLabelBadge.classList.add("badge-poor");
        }
      }

      // Color-code current QoE value
      if (qoeText) {
        if (localData.qoe < 2.5) qoeText.style.color = "#ef4444";
        else if (localData.qoe < 3.5) qoeText.style.color = "#facc15";
        else qoeText.style.color = "#22c55e";
      }

      // Update network metrics
      if (bandwidthEl) {
        bandwidthEl.textContent = `${localData.bandwidth.toFixed(1)} Mbps`;
      }
      if (latencyEl) {
        latencyEl.textContent = `${localData.latency.toFixed(0)} ms`;
      }

      // Display alerts
      if (localData.alerts) {
        displayAlerts(localData.alerts);
      }

      // Update session statistics
      if (localData.session_stats) {
        updateSessionStats(localData.session_stats);
      }

      // Update QoE history chart
      if (qoeChart) {
        const now = new Date();
        const label = now.toLocaleTimeString("en-US", {
          minute: "2-digit",
          second: "2-digit",
        });

        qoeChart.data.labels.push(label);
        qoeChart.data.datasets[0].data.push(localData.qoe);

        if (qoeChart.data.labels.length > maxHistoryPoints) {
          qoeChart.data.labels.shift();
          qoeChart.data.datasets[0].data.shift();
        }

        qoeChart.update("none");
      }
    }
  } 
  // Handle single-participant mode (legacy/backward compatibility)
  else {
    // Update single participant display
    if (qoeText) qoeText.textContent = data.qoe.toFixed ? data.qoe.toFixed(2) : data.qoe;
    
    if (qoeLabelBadge && data.label) {
      qoeLabelBadge.textContent = data.label;
      qoeLabelBadge.className = "qoe-label-badge";
      if (data.label === "Excellent") {
        qoeLabelBadge.classList.add("badge-excellent");
      } else if (data.label === "Good") {
        qoeLabelBadge.classList.add("badge-good");
      } else if (data.label === "Fair") {
        qoeLabelBadge.classList.add("badge-fair");
      } else {
        qoeLabelBadge.classList.add("badge-poor");
      }
    }

    if (qoeText) {
      if (data.qoe < 2.5) qoeText.style.color = "#ef4444";
      else if (data.qoe < 3.5) qoeText.style.color = "#facc15";
      else qoeText.style.color = "#22c55e";
    }

    if (bandwidthEl) {
      bandwidthEl.textContent = typeof data.bandwidth === "number" 
        ? `${data.bandwidth.toFixed(1)} Mbps` 
        : "-- Mbps";
    }
    if (latencyEl) {
      latencyEl.textContent = typeof data.latency === "number" 
        ? `${data.latency.toFixed(0)} ms` 
        : "-- ms";
    }

    if (data.alerts) {
      displayAlerts(data.alerts);
    }

    if (data.session_stats) {
      updateSessionStats(data.session_stats);
    }

    if (qoeChart) {
      const now = new Date();
      const label = now.toLocaleTimeString("en-US", {
        minute: "2-digit",
        second: "2-digit",
      });

      qoeChart.data.labels.push(label);
      qoeChart.data.datasets[0].data.push(data.qoe);

      if (qoeChart.data.labels.length > maxHistoryPoints) {
        qoeChart.data.labels.shift();
        qoeChart.data.datasets[0].data.shift();
      }

      qoeChart.update("none");
    }
  }
};
