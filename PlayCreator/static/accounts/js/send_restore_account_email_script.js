document.addEventListener("DOMContentLoaded", function () {
    function getCSRFToken() {
        const tokenElement = document.querySelector('[name=csrfmiddlewaretoken]');
        return tokenElement ? tokenElement.value : '';
    }

    async function fetchWithTimeout(url, data, timeout = 10000) {
        const controller = new AbortController();
        const id = setTimeout(() => controller.abort(), timeout);
        data.signal = controller.signal;

        try {
            const response = await fetch(url, data);
            clearTimeout(id);
            return response;
        } catch (error) {
            clearTimeout(id);
            throw error;
        }
    }

    const sendRestoreAccountEmailForm = document.querySelector('#sendRestoreAccountEmailForm');
    if (!sendRestoreAccountEmailForm) return;

    const modalSendRestoreAccountEmail = document.getElementById('modalSendRestoreAccountEmail');
    if (!modalSendRestoreAccountEmail) return;

    const modalSendRestoreAccountEmailButtons = modalSendRestoreAccountEmail.querySelectorAll('button');
    if (!modalSendRestoreAccountEmailButtons.length) return;

    sendRestoreAccountEmailForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const url = this.getAttribute('action');
        if (!url) return;

        const formData = new FormData(this);
        const submitButton = document.activeElement;
        if (!submitButton) return;

        const spinner = document.createElement('div');
        spinner.classList.add('spinner-border', 'spinner-border-sm', 'text-dark', 'ms-2');
        spinner.setAttribute('role', 'status');
        submitButton.appendChild(spinner);
        submitButton.setAttribute('disabled', true);
        modalSendRestoreAccountEmailButtons.forEach(button => button.setAttribute('disabled', true));
        
        try {
            const response = await fetchWithTimeout(url, {
                method: 'POST',
                body: formData,
                headers: {
                    "X-Requested-With": "XMLHttpRequest",
                    "X-CSRFToken": getCSRFToken(),
                }
            }, 10000)
        
            const data = await response.json();

            if (response.status === 429) {
                show429WarningModal(data.message || gettext("Слишком частые запросы. Попробуйте снова через несколько минут."));
                return;
            }

            if (!response.ok) {
                throw new Error(gettext('Ошибка сети: %s').replace('%s', response.status));
            }

            const errorElements = document.querySelectorAll(".error-message");
            errorElements.forEach((el) => el.remove());
            const invalidFields = document.querySelectorAll(".is-invalid");
            invalidFields.forEach((field) => field.classList.remove("is-invalid"));

            if (data.success) {
                const formErrorsContainer = document.getElementById("sendRestoreAccountEmailForm-FormErrors");
                const successMessage = document.createElement("div");
                successMessage.classList.add("alert", "alert-success", "error-message");
                successMessage.textContent = data.message;
                if (formErrorsContainer) {
                    formErrorsContainer.append(successMessage);
                }
            } else if (data.errors) {
                for (const [field, messages] of Object.entries(data.errors)) {
                    const messageText = messages.join(" ");
                    if (field === "__all__" || field === "non_field_errors") {
                        const formErrorsContainer = document.getElementById("sendRestoreAccountEmailForm-FormErrors");
                        if (formErrorsContainer) {
                            const formErrorsMessage = document.createElement("div");
                            formErrorsMessage.classList.add("alert", "alert-danger", "error-message");
                            formErrorsMessage.textContent = messageText;
                            formErrorsContainer.append(formErrorsMessage);
                        }
                    } else {
                        const input = document.getElementById(`id_${field}`);
                        const errorsContainer = document.getElementById(`sendRestoreAccountEmailForm-${field}Errors`);
                        if (input && errorsContainer) {
                            input.classList.add("is-invalid");
                            const inputErrorsMessage = document.createElement("div");
                            inputErrorsMessage.classList.add("error-message", "text-danger");
                            inputErrorsMessage.textContent = messageText;
                            errorsContainer.append(inputErrorsMessage);
                        }
                    }
                }
            }
        } catch (error) {
            const errorElements = document.querySelectorAll(".error-message");
            errorElements.forEach((el) => el.remove());
            const invalidFields = document.querySelectorAll(".is-invalid");
            invalidFields.forEach((field) => field.classList.remove("is-invalid"));

            console.error(gettext("Ошибка при отправке запроса:"), error);

            let errorMessage;
            if (error.name === "AbortError") {
                errorMessage = gettext("Превышено время ожидания ответа от сервера. Попробуйте позже.");
            } else {
                errorMessage = gettext("Ошибка. Попробуйте позже.");
            }

            const formErrorsContainer = document.getElementById("sendRestoreAccountEmailForm-FormErrors");
            if (formErrorsContainer) {
                const formErrorsMessage = document.createElement("div");
                formErrorsMessage.classList.add("alert", "alert-danger", "error-message");
                formErrorsMessage.textContent = errorMessage;
                formErrorsContainer.append(formErrorsMessage);
            }
        } finally {
            submitButton.removeChild(spinner);
            modalSendRestoreAccountEmailButtons.forEach(button => button.removeAttribute('disabled'));
        }
    });
});


