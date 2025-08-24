function getCSRFToken() {
    return document.querySelector('[name=csrfmiddlewaretoken]').value;
}

function loginViaProvider(button) {
    const url = button.getAttribute('data-url');
    fetch(url, {
        method: "POST",
        headers: {
            "X-Requested-With": "XMLHttpRequest",
            "Content-Type": "application/json",
            "X-CSRFToken": getCSRFToken(),
        },
    })
    .then(response => response.json())
    .then(data => {
        if (data.redirect_url) {
            window.location.href = data.redirect_url;
        } else {
            alert(data.error || "An error occurred.");
        }
    })
    // .catch(error => {
    //     console.error("Error:", error);
    //     alert("Failed to initiate social login.");
    // });    
}

