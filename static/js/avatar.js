// Update Avatar on Mood Change (call after log)
function updateLiveAvatar(avatarType, mood) {
    const player = document.querySelector('#live-avatar lottie-player');
    if (player) {
        player.load(`${window.location.origin}/static/avatars/${avatarType}_${mood.replace('.png', '')}.json`);
        player.play();
    }
}

// For Profile Preview
document.addEventListener('DOMContentLoaded', () => {
    const radios = document.querySelectorAll('input[name="avatar_type"]');
    radios.forEach(radio => {
        radio.addEventListener('change', (e) => {
            const mood = document.querySelector('input[name="current_mood"]')?.value || 'happy';  // Fallback
            updateLiveAvatar(e.target.value, mood);
        });
    });
});