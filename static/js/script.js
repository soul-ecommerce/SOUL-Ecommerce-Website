document.addEventListener("DOMContentLoaded", function () {
    const profile = document.querySelector(".profile-dropdown");
    const profileBtn = document.querySelector(".profile-btn");

    if (profile && profileBtn) {
        profileBtn.addEventListener("click", function (event) {
            event.stopPropagation();
            profile.classList.toggle("active");
        });

        document.addEventListener("click", function (event) {
            if (!profile.contains(event.target)) {
                profile.classList.remove("active");
            }
        });
    }
});