document.addEventListener('DOMContentLoaded', () => {
    const connectBtn = document.getElementById('connectBtn');
    const disconnectBtn = document.getElementById('disconnectBtn');
    const ipAddressInput = document.getElementById('ipAddress');
    const statusMessage = document.getElementById('statusMessage');
    const videoFeed = document.getElementById('videoFeed');
    const placeholderOverlay = document.getElementById('placeholderOverlay');
    const overlayStopBtn = document.getElementById('overlayStopBtn');

    connectBtn.addEventListener('click', async () => {
        const url = ipAddressInput.value.trim();
        if (!url) {
            statusMessage.textContent = 'Please enter a valid IP address.';
            statusMessage.style.color = '#ef4444';
            return;
        }

        statusMessage.textContent = 'Connecting...';
        statusMessage.style.color = '#94a3b8';
        connectBtn.disabled = true;

        try {
            const response = await fetch('/connect', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ url })
            });

            const data = await response.json();

            if (data.status === 'success') {
                statusMessage.textContent = 'Connected successfully!';
                statusMessage.style.color = '#10b981'; // green
                
                // Switch UI state
                connectBtn.classList.add('hidden');
                disconnectBtn.classList.remove('hidden');
                ipAddressInput.disabled = true;

                // Load video feed
                videoFeed.src = `/video_feed?t=${new Date().getTime()}`;
                videoFeed.classList.remove('hidden');
                placeholderOverlay.classList.add('hidden');
                overlayStopBtn.classList.remove('hidden');
            } else {
                statusMessage.textContent = data.message || 'Failed to connect.';
                statusMessage.style.color = '#ef4444'; // red
            }
        } catch (error) {
            statusMessage.textContent = 'Error connecting to server.';
            statusMessage.style.color = '#ef4444';
        } finally {
            connectBtn.disabled = false;
        }
    });

    disconnectBtn.addEventListener('click', async () => {
        statusMessage.textContent = 'Disconnecting...';
        
        try {
            await fetch('/disconnect', { method: 'POST' });
            
            statusMessage.textContent = 'Disconnected. Waiting for connection...';
            statusMessage.style.color = '#94a3b8';
            
            // Switch UI state
            disconnectBtn.classList.add('hidden');
            connectBtn.classList.remove('hidden');
            ipAddressInput.disabled = false;
            
            // Hide video feed
            videoFeed.src = '';
            videoFeed.classList.add('hidden');
            placeholderOverlay.classList.remove('hidden');
            overlayStopBtn.classList.add('hidden');
        } catch (error) {
            statusMessage.textContent = 'Error disconnecting.';
        }
    });

    // Link the overlay stop button to the disconnect button logic
    overlayStopBtn.addEventListener('click', () => {
        disconnectBtn.click();
    });
});
