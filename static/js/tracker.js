// Santa Tracker JavaScript
let stream = null;
let mediaRecorder = null;
let recordedChunks = [];
let isRecording = false;
let motionCheckInterval = null;
let previousMotionState = false;
let motionStopTimer = null;

const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const startBtn = document.getElementById('startBtn');
const stopBtn = document.getElementById('stopBtn');
const status = document.getElementById('status');
const motionOverlay = document.getElementById('motion-overlay');
const bboxElement = document.getElementById('bbox');

startBtn.addEventListener('click', startCamera);
stopBtn.addEventListener('click', stopCamera);

async function startCamera() {
    try {
        stream = await navigator.mediaDevices.getUserMedia({ 
            video: { width: 640, height: 480 } 
        });
        video.srcObject = stream;
        startBtn.disabled = true;
        stopBtn.disabled = false;
        status.textContent = 'Camera active - Watching for Santa...';
        
        // Start motion detection
        startMotionDetection();
    } catch (err) {
        console.error('Error accessing camera:', err);
        status.textContent = 'Error: Could not access camera';
        alert('Could not access camera. Please allow camera permissions.');
    }
}

function stopCamera() {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        stream = null;
    }
    
    if (motionCheckInterval) {
        clearInterval(motionCheckInterval);
        motionCheckInterval = null;
    }
    
    if (motionStopTimer) {
        clearTimeout(motionStopTimer);
        motionStopTimer = null;
    }
    
    if (isRecording) {
        stopRecording();
    }
    
    video.srcObject = null;
    startBtn.disabled = false;
    stopBtn.disabled = true;
    status.textContent = 'Camera off';
    motionOverlay.style.display = 'none';
    bboxElement.style.display = 'none';
}

function startMotionDetection() {
    motionCheckInterval = setInterval(async () => {
        if (video.readyState === video.HAVE_ENOUGH_DATA) {
            // Capture frame
            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;
            const ctx = canvas.getContext('2d');
            ctx.drawImage(video, 0, 0);
            
            // Convert to base64
            const imageData = canvas.toDataURL('image/jpeg', 0.8);
            
            // Send to server for motion detection
            try {
                const response = await fetch('/api/motion-detect', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ image: imageData })
                });
                
                const data = await response.json();
                
                if (data.motion) {
                    // Motion detected
                    motionOverlay.style.display = 'block';
                    
                    if (data.bbox) {
                        // Show bounding box
                        const rect = video.getBoundingClientRect();
                        const scaleX = rect.width / video.videoWidth;
                        const scaleY = rect.height / video.videoHeight;
                        
                        bboxElement.style.display = 'block';
                        bboxElement.style.left = (data.bbox.x * scaleX) + 'px';
                        bboxElement.style.top = (data.bbox.y * scaleY) + 'px';
                        bboxElement.style.width = (data.bbox.w * scaleX) + 'px';
                        bboxElement.style.height = (data.bbox.h * scaleY) + 'px';
                    }
                    
                    // Cancel any pending stop timer since motion detected again
                    if (motionStopTimer) {
                        clearTimeout(motionStopTimer);
                        motionStopTimer = null;
                    }
                    
                    // Start recording if not already recording
                    if (!isRecording) {
                        startRecording();
                    }
                    previousMotionState = true;
                } else {
                    // No motion
                    motionOverlay.style.display = 'none';
                    bboxElement.style.display = 'none';
                    
                    // Motion just stopped - start timer
                    if (previousMotionState && isRecording) {
                        // Clear any existing timer
                        if (motionStopTimer) {
                            clearTimeout(motionStopTimer);
                        }
                        // Wait 5 seconds before stopping
                        motionStopTimer = setTimeout(() => {
                            if (isRecording && !previousMotionState) {
                                stopRecording();
                            }
                            motionStopTimer = null;
                        }, 5000);
                    }
                    previousMotionState = false;
                }
            } catch (err) {
                console.error('Motion detection error:', err);
            }
        }
    }, 200); // Check every 200ms
}

function startRecording() {
    if (!stream) return;
    
    recordedChunks = [];
    const options = { mimeType: 'video/webm;codecs=vp9' };
    
    try {
        mediaRecorder = new MediaRecorder(stream, options);
        
        mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                recordedChunks.push(event.data);
            }
        };
        
        mediaRecorder.onstop = async () => {
            const blob = new Blob(recordedChunks, { type: 'video/webm' });
            
            // Upload to server
            const formData = new FormData();
            formData.append('video', blob, `recording_${Date.now()}.webm`);
            
            try {
                const response = await fetch('/api/upload', {
                    method: 'POST',
                    body: formData
                });
                
                const result = await response.json();
                if (result.status === 'success') {
                    status.textContent = `✅ Video saved: ${result.filename}`;
                    setTimeout(() => {
                        status.textContent = 'Camera active - Watching for Santa...';
                    }, 3000);
                }
            } catch (err) {
                console.error('Upload error:', err);
                status.textContent = 'Error saving video';
            }
        };
        
        mediaRecorder.start(1000); // Collect data every second
        isRecording = true;
        
        // Notify server
        fetch('/api/record-start', { method: 'POST' });
    } catch (err) {
        console.error('Recording error:', err);
        // Fallback to different codec
        try {
            mediaRecorder = new MediaRecorder(stream);
            mediaRecorder.start();
            isRecording = true;
        } catch (e) {
            console.error('Fallback recording also failed:', e);
        }
    }
}

function stopRecording() {
    if (mediaRecorder && isRecording) {
        mediaRecorder.stop();
        isRecording = false;
        fetch('/api/record-stop', { method: 'POST' });
    }
}

