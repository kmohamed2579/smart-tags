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
        const modalContent = modal ? modal.querySelector('.modal-content') : null;

        if (!modal || !allowBtn || !denyBtn) {
            console.warn('Location modal elements not found');
            return;
        }

        // Reset modal to initial state
        resetModal();

        // Show custom modal first
        modal.style.display = 'flex';

        // Handler for "Allow" button
        const handleAllow = function() {
            modal.style.display = 'none';
            cleanup();

            if (!navigator.geolocation) {
                showError('المتصفح لا يدعم تحديد الموقع');
                return;
            }

            showLoading('جاري تحديد موقعك...');

            navigator.geolocation.getCurrentPosition(
                function(position) {
                    const lat = position.coords.latitude;
                    const lng = position.coords.longitude;

                    hideLoading();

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
                            showSuccess('تم إرسال موقعك بنجاح! ✅');
                        } else {
                            showError('فشل في إرسال الموقع، يمكنك المحاولة مرة أخرى', true);
                        }
                    })
                    .catch(function(error) {
                        console.error('Error sending location:', error);
                        showError('حدث خطأ في الاتصال، يمكنك المحاولة مرة أخرى', true);
                    });
                },
                function(error) {
                    hideLoading();
                    let message = 'تعذر تحديد الموقع';
                    let canRetry = true;

                    switch (error.code) {
                        case error.PERMISSION_DENIED:
                            message = 'تم رفض إذن تحديد الموقع';
                            canRetry = false;
                            break;
                        case error.POSITION_UNAVAILABLE:
                            message = 'معلومات الموقع غير متاحة حالياً';
                            break;
                        case error.TIMEOUT:
                            message = 'انتهت مهلة تحديد الموقع';
                            break;
                    }

                    showError(message + (canRetry ? '، يمكنك المحاولة مرة أخرى' : ''), canRetry);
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

        // Helper functions for UI feedback
        function resetModal() {
            if (modalContent) {
                modalContent.innerHTML = `
                    <h3>📍 مساعدة سريعة</h3>
                    <p>عشان نساعدك ترجع الحاجة لصاحبها أسرع، تسمح لنا نبعت موقعك الحالي لصاحبها؟ (الموقع بيتبعت له هو بس للأمان).</p>
                    <div class="modal-buttons">
                        <button id="allowLocationBtn" class="btn allow-btn">موافق، ابعت الموقع</button>
                        <button id="denyLocationBtn" class="btn deny-btn">لا، شكراً</button>
                    </div>
                `;
                // Re-attach event listeners after innerHTML reset
                const newAllowBtn = document.getElementById('allowLocationBtn');
                const newDenyBtn = document.getElementById('denyLocationBtn');
                if (newAllowBtn && newDenyBtn) {
                    newAllowBtn.addEventListener('click', handleAllow);
                    newDenyBtn.addEventListener('click', handleDeny);
                }
            }
        }

        function showLoading(message) {
            if (modalContent) {
                modalContent.innerHTML = `
                    <div class="loading-state">
                        <div class="spinner"></div>
                        <p>${message}</p>
                    </div>
                `;
                modal.style.display = 'flex';
            }
        }

        function hideLoading() {
            // Will be replaced by showSuccess or showError
        }

        function showSuccess(message) {
            if (modalContent) {
                modalContent.innerHTML = `
                    <div class="success-state">
                        <span class="success-icon">✅</span>
                        <p>${message}</p>
                        <button class="btn allow-btn" onclick="document.getElementById('locationModal').style.display='none'">حسناً</button>
                    </div>
                `;
                modal.style.display = 'flex';
            }
        }

        function showError(message, canRetry) {
            if (modalContent) {
                modalContent.innerHTML = `
                    <div class="error-state">
                        <span class="error-icon">⚠️</span>
                        <p>${message}</p>
                        <div class="modal-buttons">
                            ${canRetry ? '<button id="retryLocationBtn" class="btn allow-btn">محاولة مرة أخرى</button>' : ''}
                            <button class="btn deny-btn" onclick="document.getElementById('locationModal').style.display='none'">إغلاق</button>
                        </div>
                    </div>
                `;
                modal.style.display = 'flex';

                if (canRetry) {
                    const retryBtn = document.getElementById('retryLocationBtn');
                    if (retryBtn) {
                        retryBtn.addEventListener('click', function() {
                            resetModal();
                            handleAllow(); // Retry the location request
                        });
                    }
                }
            }
        }

        // Attach event listeners
        allowBtn.addEventListener('click', handleAllow);
        denyBtn.addEventListener('click', handleDeny);
    }

    // Expose globally for template inline scripts
    window.sendLocation = sendLocation;
})();