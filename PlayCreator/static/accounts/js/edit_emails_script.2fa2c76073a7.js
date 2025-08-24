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

    const addEmailForm = document.querySelector('#addEmailForm');
    const emailManagementForm = document.querySelector('#emailManagementForm');

    addEmailForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const url = this.getAttribute('action');
        if (!url) return;

        const formData = new FormData(this);
        const submitButton = document.activeElement;
        const addEmailFormButtons = this.querySelectorAll('button');
        const emailManagementFormButtons = emailManagementForm.querySelectorAll('button');
        if (!submitButton) return;

        const actionType = submitButton.getAttribute('name');
        formData.append(actionType, '');

        const spinner = document.createElement('div');
        spinner.classList.add('spinner-border', 'spinner-border-sm', 'text-dark', 'ms-2');
        spinner.setAttribute('role', 'status');
        submitButton.appendChild(spinner);
        addEmailFormButtons.forEach(button => button.setAttribute('disabled', true));
        emailManagementFormButtons.forEach(button => button.setAttribute('disabled', true));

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
                const formErrorsContainer = document.getElementById("emailManagementForm-FormErrors");
                formErrorsContainer.append(successMessage);
                
                const emailsContainer = document.getElementById('emailsRadiosContainer');

                const radioContainer = document.createElement("div");
                radioContainer.setAttribute('id', `radioContainer-${data.email_id}`);
                radioContainer.classList.add('hstack', 'gap-3', 'my-3');

                const radioWrapper =  document.createElement("div");
                radioWrapper.classList.add('form-check');
                radioContainer.appendChild(radioWrapper);

                const newRadio = document.createElement("input");
                newRadio.setAttribute('type', 'radio');
                newRadio.setAttribute('id', data.email_id);
                newRadio.setAttribute('name', data.name);
                newRadio.setAttribute('value', data.email);
                newRadio.classList.add('form-check-input');

                const newRadioLabel = document.createElement('label');
                newRadioLabel.setAttribute('for', data.email_id);
                newRadioLabel.classList.add('form-check-label');
                newRadioLabel.textContent = data.email
                
                radioWrapper.appendChild(newRadio);
                radioWrapper.appendChild(newRadioLabel);

                const emailVerified=document.createElement('div');
                if (data.verified === 'Подтверждён') {
                    emailVerified.classList.add('text-success');
                }
                else {
                    emailVerified.classList.add('text-danger');
                }
                emailVerified.textContent = data.verified;

                radioContainer.appendChild(emailVerified);
                emailsContainer.appendChild(radioContainer);
            } else if (data.errors) {
                for (const [field, messages] of Object.entries(data.errors)) {
                    if (field === "__all__" || field === "non_field_errors") {
                        const formErrorsMessage = document.createElement("div");
                        formErrorsMessage.classList.add("alert", "alert-danger", "error-message");
                        formErrorsMessage.textContent = messages.join(" ");
                        const formErrorsContainer = document.getElementById("emailManagementForm-FormErrors");
                        formErrorsContainer.append(formErrorsMessage);
                    } else {
                        const input = document.getElementById(`id_${field}`);
                        const inputErrorsContainer = document.getElementById(`addEmailForm-${field}Errors`);
                        if (input) {
                            input.classList.add("is-invalid");
                            const inputErrorsMessage = document.createElement("div");
                            inputErrorsMessage.classList.add("error-message", "text-danger");
                            inputErrorsMessage.textContent = messages.join(" ");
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

            const formErrorsContainer = document.getElementById("emailManagementForm-FormErrors");
            if (formErrorsContainer) {
                const formErrorsMessage = document.createElement("div");
                formErrorsMessage.classList.add("alert", "alert-danger", "error-message");
                formErrorsMessage.textContent = errorMessage;
                formErrorsContainer.append(formErrorsMessage);
            }
        } finally {
            submitButton.removeChild(spinner);
            addEmailFormButtons.forEach(button => button.removeAttribute('disabled'));
            emailManagementFormButtons.forEach(button => button.removeAttribute('disabled'));
        }
    })

    emailManagementForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const url = this.getAttribute('action');
        if (!url) return;

        const formData = new FormData(this);
        const submitButton = document.activeElement;
        const addEmailFormButtons = addEmailForm.querySelectorAll('button');
        const emailManagementFormButtons = this.querySelectorAll('button');
        if (!submitButton) return;

        const actionType = submitButton.getAttribute('name');
        formData.append(actionType, '');

        const spinner = document.createElement('div');
        spinner.classList.add('spinner-border', 'spinner-border-sm', 'text-dark', 'ms-2');
        spinner.setAttribute('role', 'status');
        submitButton.appendChild(spinner);
        addEmailFormButtons.forEach(button => button.setAttribute('disabled', true));
        emailManagementFormButtons.forEach(button => button.setAttribute('disabled', true));

        const selectedCheckboxId = this.querySelector('input[name="email"]:checked').getAttribute('id');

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
                if (data.message.length > 0) {
                    const messageText = data.message.join(" ");
                    const successMessage = document.createElement("div");
                    successMessage.classList.add("alert", "alert-success", "error-message");
                    successMessage.textContent = messageText;
                    const formErrorsContainer = document.getElementById("emailManagementForm-FormErrors");
                    formErrorsContainer.append(successMessage);
                }
                if (actionType == 'action_remove') {
                    const selectedEmailRadioContainer = document.getElementById(`radioContainer-${selectedCheckboxId}`);
                    selectedEmailRadioContainer.remove();
                } else if (actionType == 'action_primary') {
                    const primaryEmailBudge = document.getElementById('primaryEmailBudge');
                    const currentPrimaryEmailRadioContainer = primaryEmailBudge.parentElement;
                    currentPrimaryEmailRadioContainer.removeChild(primaryEmailBudge);
                    const newPrimaryEmailRadioContainer = document.getElementById(`radioContainer-${selectedCheckboxId}`);
                    newPrimaryEmailRadioContainer.appendChild(primaryEmailBudge);
                }
            } else {
                if (data.message.length > 0) {
                    const messageText = data.message.join(" ");
                    const errorMessage = document.createElement("div");
                    errorMessage.classList.add("alert", "alert-danger", "error-message");
                    errorMessage.textContent = messageText;
                    const formErrorsContainer = document.getElementById("emailManagementForm-FormErrors");
                    formErrorsContainer.append(errorMessage);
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

            const formErrorsContainer = document.getElementById("emailManagementForm-FormErrors");
            if (formErrorsContainer) {
                const formErrorsMessage = document.createElement("div");
                formErrorsMessage.classList.add("alert", "alert-danger", "error-message");
                formErrorsMessage.textContent = errorMessage;
                formErrorsContainer.append(formErrorsMessage);
            }
        } finally {
            submitButton.removeChild(spinner);
            addEmailFormButtons.forEach(button => button.removeAttribute('disabled'));
            emailManagementFormButtons.forEach(button => button.removeAttribute('disabled'));
        }
    })
})
