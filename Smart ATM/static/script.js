// Check JavaScript connection
alert("Smart ATM JavaScript Connected!");

// Deposit Validation
const depositForm = document.getElementById("depositForm");

if (depositForm) {
    depositForm.addEventListener("submit", function(event) {
        const amount = Number(document.getElementById("amount").value);

        if (amount <= 0) {
            alert("Enter a valid deposit amount!");
            event.preventDefault();
        } else {
            if (!confirm("Confirm deposit of Rs." + amount + "?")) {
                event.preventDefault();
            }
        }
    });
}

// Withdraw Validation
const withdrawForm = document.getElementById("withdrawForm");

if (withdrawForm) {
    withdrawForm.addEventListener("submit", function(event) {
        const amount = Number(document.getElementById("amount").value);

        if (amount <= 0 || amount > 10000) {
            alert("Enter amount between Rs.1 and Rs.10000!");
            event.preventDefault();
        } else {
            if (!confirm("Confirm withdrawal of Rs." + amount + "?")) {
                event.preventDefault();
            }
        }
    });
}