// Library JavaScript
const libraryContent = document.getElementById('library-content');
const refreshBtn = document.getElementById('refreshBtn');

refreshBtn.addEventListener('click', loadLibrary);

async function loadLibrary() {
    libraryContent.innerHTML = '<div class="loading">Loading evidence library...</div>';
    
    try {
        const response = await fetch('/api/library');
        const data = await response.json();
        
        if (data.videos.length === 0) {
            libraryContent.innerHTML = '<div class="empty-library">📹 No evidence videos found yet. Start tracking Santa to capture evidence!</div>';
            return;
        }
        
        libraryContent.innerHTML = data.videos.map(video => `
            <div class="video-card" onclick="playVideo('${video.filename}')">
                <h3>📼 ${video.filename}</h3>
                <div class="video-info">📅 ${video.date}</div>
                <div class="video-info">💾 ${video.size}</div>
                <div class="video-actions">
                    <button class="btn btn-primary" onclick="event.stopPropagation(); playVideo('${video.filename}')">▶️ Play</button>
                </div>
            </div>
        `).join('');
    } catch (err) {
        console.error('Error loading library:', err);
        libraryContent.innerHTML = '<div class="empty-library">❌ Error loading library. Please try again.</div>';
    }
}

function playVideo(filename) {
    window.location.href = `/player/${encodeURIComponent(filename)}`;
}

// Load library on page load
loadLibrary();

