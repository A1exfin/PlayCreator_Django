function show429WarningModal(message) {
    const warningMessage = document.getElementById("warningMessage");
    if (warningMessage) {
        warningMessage.textContent = message;
    }
    const warningModal = new bootstrap.Modal(document.getElementById("warningModal"));
    warningModal.show();
}