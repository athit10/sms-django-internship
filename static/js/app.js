document.addEventListener("DOMContentLoaded", function () {
    var button = document.getElementById("sidebar-toggle");
    var sidebar = document.getElementById("sidebar");
    if (button && sidebar) {
        button.addEventListener("click", function () {
            sidebar.classList.toggle("hidden");
        });
    }
});
