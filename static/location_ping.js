/**
 * Smart Tags - Location Ping Module
 * Handles geolocation permission and sending location to server
 */

(function() {
    'use strict';

    function sendLocation(userId) {
        const modal = document.getElementById('locationModal');
        const allowBtn = document.getElementById('allowLocationBtn');
        const denyBtn = document.getElementById('denyLocationBtn');

        if (!modal || !allowBtn || !denyBtn) {
            console.warn('Location modal elements not found');
            return;
        }

        // Show custom modal first
        modal.style.display = 'flex';

        // Handler for "Allow" button
        const handleAllow = function() {
            modal.style.display = 'none';
            cleanup();

            if (!navigator.geolocation) {
                console.log('Geolocation not supported');
                return;
            }

            navigator.geolocation.getCurrentPosition(
                function(position) {
                    const lat = position.coords.latitude;
                    const lng = position.coords.longitude;

                    // Send location to server
                    fetch('/ping_location', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            user_id: userId,
                            latitude: lat,
                            longitude: lng
                        })
                    })
                    .then(function(response) {
                        if (response.ok) {
                            console.log('Location sent successfully');
                        } else {
                            console.warn('Failed to send location:', response.status);
                        }
                    })
                    .catch(function(error) {
                        console.error('Error sending location:', error);
                    });
                },
                function(error) {
                    console.log('Geolocation permission denied or error:', error.message);
                },
                {
                    enableHighAccuracy: true,
                    timeout: 10000,
                    maximumAge: 0
                }
            );
        };

        // Handler for "Deny" button
        const handleDeny = function() {
            modal.style.display = 'none';
            cleanup();
        };

        // Cleanup event listeners
        function cleanup() {
            allowBtn.removeEventListener('click', handleAllow);
            denyBtn.removeEventListener('click', handleDeny);
        }

        // Attach event listeners
        allowBtn.addEventListener('click', handleAllow);
        denyBtn.addEventListener('click', handleDeny);
    }

    // Expose globally for template inline scripts
    window.sendLocation = sendLocation;
})();