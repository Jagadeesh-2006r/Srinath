// Interactive elements
document.addEventListener('DOMContentLoaded', function() {
    // Find nearby techs button
    const findTechsBtn = document.getElementById('find-techs');
    const nearbyTechs = document.getElementById('nearby-techs');
    const mapOverlay = document.getElementById('map-overlay');
    const useCurrentLocationBtn = document.getElementById('use-current-location');
    
    findTechsBtn.addEventListener('click', function() {
        // Show loading state
        mapOverlay.innerHTML = '<h3>Locating nearby technicians...</h3><div class="spinner"><i class="fas fa-spinner fa-spin fa-3x"></i></div>';
        
        // Fetch nearby technicians from API
        fetch('/api/nearby-techs')
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    mapOverlay.style.display = 'none';
                    nearbyTechs.style.display = 'block';
                    
                    // Animate markers
                    const markers = document.querySelectorAll('.map-marker');
                    markers.forEach(marker => {
                        marker.style.opacity = '1';
                    });
                } else {
                    mapOverlay.innerHTML = '<h3>Error finding technicians</h3><p>Please try again later</p>';
                }
            })
            .catch(error => {
                console.error('Error:', error);
                mapOverlay.innerHTML = '<h3>Error finding technicians</h3><p>Please try again later</p>';
            });
    });
    
    useCurrentLocationBtn.addEventListener('click', function() {
        if (navigator.geolocation) {
            navigator.geolocation.getCurrentPosition(
                function(position) {
                    alert(`Location found: ${position.coords.latitude}, ${position.coords.longitude}`);
                    // You can use these coordinates to find nearby technicians
                },
                function(error) {
                    alert('Error getting location: ' + error.message);
                }
            );
        } else {
            alert('Geolocation is not supported by this browser.');
        }
    });
    
    // Handle booking button clicks
    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('tech-action') && e.target.tagName === 'BUTTON') {
            const techId = e.target.getAttribute('data-tech-id');
            document.getElementById('tech-id').value = techId;
            document.querySelector('.booking-form form').submit();
        }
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