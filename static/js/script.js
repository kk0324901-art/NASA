// Initialize map centered roughly at equator with zoom level 2
const map = L.map('map').setView([20, 0], 2);

// Add OpenStreetMap tile layer
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution:
        '&copy; <a href="http://osm.org/copyright">OpenStreetMap</a> contributors',
    maxZoom: 18,
}).addTo(map);

// Fetch blooming events from backend and plot on map
function loadBloomingEvents() {
    fetch('/api/blooming_events')
        .then(response => response.json())
        .then(events => {
            events.forEach(event => {
                const marker = L.circleMarker([event.latitude, event.longitude], {
                    radius: 8,
                    fillColor: '#2d6a4f',
                    color: '#1b4332',
                    weight: 2,
                    opacity: 1,
                    fillOpacity: 0.8,
                }).addTo(map);

                const popupContent = `
                <div style="font-weight:bold; font-size:1.1em; margin-bottom:6px;">${event.species}</div>
                <div><strong>Location:</strong> ${event.location}</div>
                <div><strong>Date:</strong> ${event.event_date}</div>
                <div><strong>Details:</strong> ${event.details || 'N/A'}</div>`;

                marker.bindPopup(popupContent);
            });
        })
        .catch(err => {
            console.error('Error fetching blooming events:', err);
            alert('Unable to load blooming events from server.');
        });
}

// Load events on page load
loadBloomingEvents();

// Handle form submit to add new blooming event
const form = document.getElementById('event-form');
const formMessage = document.getElementById('form-message');

form.addEventListener('submit', function(e) {
    e.preventDefault();

    const formData = {
        species: form.species.value.trim(),
        location: form.location.value.trim(),
        event_date: form.event_date.value,
        latitude: parseFloat(form.latitude.value),
        longitude: parseFloat(form.longitude.value),
        details: form.details.value.trim(),
    };

    formMessage.textContent = '';
    formMessage.style.color = 'green';

    // Simple validation
    if (!formData.species || !formData.location || !formData.event_date ||
        isNaN(formData.latitude) || isNaN(formData.longitude)) {
        formMessage.textContent = 'Please fill in all required fields correctly.';
        formMessage.style.color = 'red';
        return;
    }

    // Send data to API
    fetch('/api/add_event', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
    })
    .then(res => {
        if (!res.ok) throw new Error('Failed to add event');
        return res.json();
    })
    .then(data => {
        formMessage.textContent = data.message || 'Event added successfully!';
        // Reset form
        form.reset();

        // Reload markers on map
        map.eachLayer(layer => {
            if(layer instanceof L.CircleMarker) map.removeLayer(layer);
        });
        loadBloomingEvents();
    })
    .catch(err => {
        formMessage.textContent = 'Error adding event. Try again.';
        formMessage.style.color = 'red';
        console.error(err);
    });
});
