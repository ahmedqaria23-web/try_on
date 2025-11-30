const video = document.getElementById('video');
const canvas = document.getElementById('outputCanvas');
const ctx = canvas.getContext('2d');
const carousel = document.getElementById('carousel');
const loading = document.getElementById('loading');

let currentGlassesId = null;
let isStreaming = false;

// API Base URL - assumes backend is on same host/port for now, or proxied
const API_BASE = window.location.origin; 

async function init() {
    try {
        // Load glasses list
        const res = await fetch(`${API_BASE}/list_glasses`);
        const data = await res.json();
        
        if (data.glasses && data.glasses.length > 0) {
            currentGlassesId = data.glasses[0]; // Default to first
            renderCarousel(data.glasses);
        }

        // Start Camera
        const stream = await navigator.mediaDevices.getUserMedia({
            video: {
                facingMode: 'user',
                width: { ideal: 640 },
                height: { ideal: 480 }
            }
        });
        video.srcObject = stream;
        await video.play();
        
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        
        isStreaming = true;
        loading.style.display = 'none';
        processFrame();

    } catch (err) {
        console.error("Init error:", err);
        loading.textContent = "Camera Error: " + err.message;
    }
}

function renderCarousel(glassesList) {
    carousel.innerHTML = '';
    glassesList.forEach(glass => {
        const div = document.createElement('div');
        div.className = `glass-item ${glass === currentGlassesId ? 'active' : ''}`;
        div.onclick = () => selectGlass(glass, div);
        
        const img = document.createElement('img');
        img.src = `${API_BASE}/glasses/${glass}`;
        
        div.appendChild(img);
        carousel.appendChild(div);
    });
}

function selectGlass(id, element) {
    currentGlassesId = id;
    document.querySelectorAll('.glass-item').forEach(el => el.classList.remove('active'));
    element.classList.add('active');
}

async function processFrame() {
    if (!isStreaming) return;

    const tempCanvas = document.createElement('canvas');
    tempCanvas.width = video.videoWidth;
    tempCanvas.height = video.videoHeight;
    const tempCtx = tempCanvas.getContext('2d');
    tempCtx.drawImage(video, 0, 0);
    
    const imageData = tempCanvas.toDataURL('image/jpeg', 0.6);

    try {
        const res = await fetch(`${API_BASE}/process`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                image: imageData,
                glasses_id: currentGlassesId
            })
        });

        if (res.ok) {
            const data = await res.json();
            const img = new Image();
            img.onload = () => {
                ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
                requestAnimationFrame(processFrame);
            };
            img.src = data.image;
        } else {
            console.error("API Error");
            setTimeout(() => requestAnimationFrame(processFrame), 500);
        }
    } catch (e) {
        console.error("Network Error", e);
        setTimeout(() => requestAnimationFrame(processFrame), 500);
    }
}

init();
