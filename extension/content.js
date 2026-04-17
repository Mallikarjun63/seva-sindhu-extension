chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === "fill_form_v4") {
        const payload = request.data || {};
        
        const setVal = (id, value, isRadio = false) => {
            if (value === undefined || value === null || value === '') return; 

            try {
                let el = document.getElementById(id);
                if (!el) {
                    const iframes = document.querySelectorAll('iframe');
                    for (let f of iframes) {
                        try { if (f.contentDocument) el = f.contentDocument.getElementById(id); if(el) break; } catch(e){}
                    }
                }

                if (!el) {
                    // Fail silently, elements like Joint Allottee might be hidden/dynamic on the site
                    console.log(`Skipped missing DOM field: [${id}]`);
                    return;
                }

                // FIX: Many portal fields (like Date of Birth 7325) are rendered as 'disabled' or 'readonly' to force you to use their datepicker widget. 
                // We must strip these blocks off first so the injected text is accepted by the DOM.
                el.removeAttribute('disabled');
                el.removeAttribute('readonly');
                el.disabled = false;
                el.readOnly = false;

                if (isRadio) {
                    el.checked = true;
                    el.dispatchEvent(new Event('change', { bubbles: true }));
                    el.dispatchEvent(new MouseEvent('click', { bubbles: true }));
                    return;
                }

                if (el.tagName === 'SELECT') {
                    el.value = value;
                } else {
                    const nativeInputValueSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value')?.set;
                    const nativeTextAreaValueSetter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value')?.set;
                    
                    if (el.tagName === 'TEXTAREA' && nativeTextAreaValueSetter) {
                        nativeTextAreaValueSetter.call(el, value);
                    } else if (nativeInputValueSetter) {
                        nativeInputValueSetter.call(el, value);
                    } else {
                        el.value = value;
                    }
                }

                el.dispatchEvent(new Event('input', { bubbles: true }));
                el.dispatchEvent(new Event('change', { bubbles: true }));
                el.dispatchEvent(new Event('blur', { bubbles: true }));
                
                el.style.border = '2px solid #16a34a'; 
                el.style.backgroundColor = '#f0fdf4';
            } catch (err) {
                console.error(`Error attempting to set field: [${id}]`, err);
            }
        };

        try {
            console.log("Seva Sindhu Ext: Safely injecting mapping...");

            // Select Dropdowns
            setVal('7334', payload['7334']);
            setVal('7571', payload['7571']);
            setVal('137210', payload['137210']);
            setVal('7313', payload['7313']);
            setVal('131639', payload['131639']);
            setVal('7342', payload['7342']);
            
            // Texts
            setVal('7329', payload['7329']);
            setVal('7325', payload['7325']);
            setVal('146818', payload['146818']);
            setVal('135108', payload['135108']);
            setVal('7330', payload['7330']);
            setVal('7326', payload['7326']);
            setVal('7327', payload['7327']);
            setVal('7328', payload['7328']);
            setVal('7323', payload['7323']);
            setVal('7321', payload['7321']);
            setVal('28386', payload['28386']);
            setVal('7319', payload['7319']);
            setVal('7311', payload['7311']);
            setVal('7312', payload['7312']);

            // Radios
            if (payload['7332_radio']) setVal(`7332_${payload['7332_radio']}`, true, true);  
            if (payload['12360_radio']) setVal(`12360_${payload['12360_radio']}`, true, true); 

            sendResponse({ success: true });
        } catch (e) {
            console.error(e);
            sendResponse({ success: false, error: e.toString() });
        }
    }
    return true; 
});
