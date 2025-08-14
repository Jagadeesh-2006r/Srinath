// Interactive elements
document.addEventListener('DOMContentLoaded', function() {
    // Find nearby plumbers button
    const findPlumbersBtn = document.getElementById('find-plumbers');
    const nearbyPlumbers = document.getElementById('nearby-plumbers');
    const mapOverlay = document.getElementById('map-overlay');
    const useCurrentLocationBtn = document.getElementById('use-current-location');
    
    findPlumbersBtn.addEventListener('click', function() {
        // Simulate loading
        mapOverlay.innerHTML = '<h3>Locating nearby plumbers...</h3><div class="spinner"><i class="fas fa-spinner fa-spin fa-3x"></i></div>';
        
        // After delay, show results
        setTimeout(function() {
            mapOverlay.style.display = 'none';
            nearbyPlumbers.style.display = 'block';
            
            // Animate markers
            const markers = document.querySelectorAll('.map-marker');
            markers.forEach(marker => {
                marker.style.opacity = '1';
            });
        }, 1500);
    });
    
    useCurrentLocationBtn.addEventListener('click', function() {
        alert('Location access requested. In a real implementation, this would use the Geolocation API.');
    });
    
    // Booking buttons for nearby plumbers
    document.querySelectorAll('.plumber-action .btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const plumberName = this.closest('.plumber-item').querySelector('h5').textContent;
            alert(`Booking request sent to ${plumberName}. They will contact you shortly to confirm.`);
        });
    });
    
    // Service cards booking buttons
    document.querySelectorAll('.service-card .btn').forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const serviceName = this.closest('.service-content').querySelector('h3').textContent;
            document.getElementById('service-type').value = serviceName;
            document.getElementById('booking').scrollIntoView({ behavior: 'smooth' });
        });
    });
});



// Update the findPlumbersBtn click handler
findPlumbersBtn.addEventListener('click', function() {
    // Show loading state
    mapOverlay.innerHTML = '<h3>Locating nearby plumbers...</h3><div class="spinner"><i class="fas fa-spinner fa-spin fa-3x"></i></div>';
    
    // Fetch nearby plumbers from API
    fetch('/api/nearby-plumbers')
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                mapOverlay.style.display = 'none';
                nearbyPlumbers.style.display = 'block';
                
                // Animate markers
                const markers = document.querySelectorAll('.map-marker');
                markers.forEach(marker => {
                    marker.style.opacity = '1';
                });
            } else {
                mapOverlay.innerHTML = '<h3>Error finding plumbers</h3><p>Please try again later</p>';
            }
        })
        .catch(error => {
            console.error('Error:', error);
            mapOverlay.innerHTML = '<h3>Error finding plumbers</h3><p>Please try again later</p>';
        });
});

// Handle booking button clicks
document.addEventListener('click', function(e) {
    if (e.target.classList.contains('book-plumber')) {
        const plumberId = e.target.getAttribute('data-plumber-id');
        document.getElementById('plumber-id').value = plumberId;
        document.querySelector('.booking-form form').submit();
    }
});