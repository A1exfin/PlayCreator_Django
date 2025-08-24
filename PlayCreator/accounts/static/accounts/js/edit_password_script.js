document.addEventListener("DOMContentLoaded", function() {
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

    const changePasswordForm = document.querySelector('#changePasswordForm');

    changePasswordForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const url = this.getAttribute('action');
        if (!url) return;

        const formData = new FormData(this);
        const submitButton = document.activeElement;
        const changePasswordFormButtons = this.querySelectorAll('button');
        if (!submitButton) return;

        const spinner = document.createElement('div');
        spinner.classList.add('spinner-border', 'spinner-border-sm', 'text-dark', 'ms-2');
        spinner.setAttribute('role', 'status');
        submitButton.appendChild(spinner);
        changePasswordFormButtons.forEach(button => button.setAttribute('disabled', true));

        try {
            const response = await fetchWithTimeout(url, {
                method: 'POST',
                body: formData,
                headers: {
                    "X-Requested-With": "XMLHttpRequest",
                    "X-CSRFToken": getCSRFToken(),
                }
            }, 10000)

            const errorElements = document.querySelectorAll(".error-message");
            errorElements.forEach((el) => el.remove());
            const invalidFields = document.querySelectorAll(".is-invalid");
            invalidFields.forEach((field) => field.classList.remove("is-invalid"));
            
            const data = await response.json();

            if (response.status === 429) {
                show429WarningModal(data.message || gettext("Слишком частые запросы. Попробуйте снова через несколько минут."));
                return;
            }
      
            if (!response.ok) {
                throw new Error(gettext('Ошибка сети: %s').replace('%s', response.status));
            }

            if (data.success) {
                const messageText = data.message.join(" ");
                const successMessage = document.createElement("div");
                successMessage.classList.add("alert", "alert-success", "error-message");
                successMessage.textContent = messageText;
                formErrors = document.getElementById("changePasswordForm-FormErrors");
                formErrors.append(successMessage);
                // const fields = changePasswordForm.querySelectorAll('input');
                // fields.forEach((fld) => fld.value = '')
            } else if (data.errors) {
                for (const [field, messages] of Object.entries(data.errors)) {
                    const messageText = messages.join(" ");
                    if (field === "__all__" || field === "non_field_errors") {
                        const formErrorsContainer = document.getElementById("changePasswordForm-FormErrors");
                        if (formErrorsContainer) {
                            const formErrorsMessage = document.createElement("div");
                            formErrorsMessage.classList.add("alert", "alert-danger", "error-message");
                            formErrorsMessage.textContent = messageText;
                            formErrorsContainer.append(formErrorsMessage);
                        }
                    } else {
                        const input = document.getElementById(`id_${field}`);
                        const inputErrorsContainer = document.getElementById(`changePasswordForm-${field}Errors`);
                        if (input && inputErrorsContainer) {
                            input.classList.add("is-invalid");
                            const inputErrorsMessage = document.createElement("div");
                            inputErrorsMessage.classList.add("error-message", "text-danger");
                            inputErrorsMessage.textContent = messageText;
                            inputErrorsContainer.append(inputErrorsMessage);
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

            const formErrorsContainer = document.getElementById("changePasswordForm-FormErrors");
            if (formErrorsContainer) {
                const formErrorsMessage = document.createElement("div");
                formErrorsMessage.classList.add("alert", "alert-danger", "error-message");
                formErrorsMessage.textContent = errorMessage;
                formErrorsContainer.append(formErrorsMessage);
            }
        } finally {
            submitButton.removeChild(spinner);
            changePasswordFormButtons.forEach(button => button.removeAttribute('disabled'));
        }
    })
})
