document.addEventListener('DOMContentLoaded', function () {
    const params = new URLSearchParams(window.location.search);
    const modal = params.get('modal');

    if (modal) {
        const modalIdMap = {
            'signin': 'modalSignIn',
            'signup': 'modalSignUp',
            'password-reset': 'modalSendPasswordResetEmail',
            'restore-account': 'modalSendRestoreAccountEmail',
            'warning': 'warningModal',
        };

        const modalId = modalIdMap[modal];
        if (modalId) {
            const modal = document.getElementById(modalId);

            if (modal) {
                const messageDiv = document.getElementById("modalMessage");
                if (messageDiv) {
                    const messages = messageDiv.dataset.messages.split('|').filter(msg => msg.trim());

                    if (messages.length > 0) {
                        const messageContainer = modal.querySelector('#warningMessage');
                        if (messageContainer) {
                            messageContainer.textContent = messages.join("\n");
                        }
                    }
                }
                const modalInstance = new bootstrap.Modal(modal);
                modalInstance.show();

                const newUrl = window.location.pathname + window.location.search.replace(/[\?&]modal=[^&]+/, '');
                history.replaceState({}, document.title, newUrl);
            }
        }
    }
});