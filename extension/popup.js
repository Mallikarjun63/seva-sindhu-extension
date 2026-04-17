document.getElementById('fillBtn').addEventListener('click', async () => {
    // Defensive helpers to prevent 'null' reference errors
    const getVal = (id) => {
        const el = document.getElementById(id);
        return el ? el.value : '';
    };

    const getRadio = (name) => {
        const el = document.querySelector(`input[name="${name}"]:checked`);
        return el ? el.value : '';
    };

    const payload = {
        '7334': getVal('7334'),
        '7571': getVal('7571'),
        '7329': getVal('7329'),
        '7325': getVal('7325'),
        '7332_radio': getRadio('7332'),
        '146818': getVal('146818'),
        '137210': getVal('137210'),
        '135108': getVal('135108'),
        '7330': getVal('135108'), // Duplicate parent mapping
        '7326': getVal('7326'),
        '7327': getVal('7327'),
        '7328': getVal('7328'),
        '7323': getVal('7323'),
        '7313': getVal('7313'),
        '131639': getVal('131639'),
        '7342': getVal('7342'),
        '7321': getVal('7321'),
        '28386': getVal('28386'),
        '7319': getVal('7319'),
        '7311': getVal('7311'),
        '7312': getVal('7312'),
        '12360_radio': getRadio('12360'),
    };

    // Safely send the message and gracefully handle errors
    try {
        let [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
        if (tab) {
            chrome.tabs.sendMessage(tab.id, { action: "fill_form_v4", data: payload }, (response) => {
                if (chrome.runtime.lastError) {
                    console.error("Connection Error:", chrome.runtime.lastError.message);
                    alert("Please click anywhere on your Seva Sindhu tab, press Refresh, and try again.");
                } else if (response && response.success) {
                    document.getElementById('status').style.display = 'block';
                    setTimeout(() => { document.getElementById('status').style.display = 'none'; }, 4000);
                } else {
                    console.error("Runtime error from content script.");
                }
            });
        }
    } catch (err) {
        console.error("Critical popup error:", err);
    }
});
