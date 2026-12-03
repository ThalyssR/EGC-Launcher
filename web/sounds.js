(() => {
    const toggle = document.getElementById("uiSounds");
    const key = "egc.interfaceSounds";
    let context;
    let lastClick = -Infinity;
    toggle.checked = localStorage.getItem(key) !== "off";

    function note(start, frequency, duration, peak) {
        const tone = context.createOscillator();
        const volume = context.createGain();
        tone.type = "sine";
        tone.frequency.setValueAtTime(frequency, start);
        tone.frequency.exponentialRampToValueAtTime(frequency * 0.82, start + duration);
        volume.gain.setValueAtTime(0.0001, start);
        volume.gain.exponentialRampToValueAtTime(peak, start + 0.005);
        volume.gain.exponentialRampToValueAtTime(0.0001, start + duration);
        tone.connect(volume).connect(context.destination);
        tone.onended = () => { tone.disconnect(); volume.disconnect(); };
        tone.start(start);
        tone.stop(start + duration);
    }

    async function play(selection) {
        if (!toggle.checked || document.hidden || performance.now() - lastClick < 65) return;
        lastClick = performance.now();
        try {
            context ??= new AudioContext();
            if (context.state === "suspended") await context.resume();
            if (context.state !== "running" || !toggle.checked) return;
            const now = context.currentTime;
            note(now, selection ? 530 : 430, 0.047, 0.024);
            if (selection) note(now + 0.037, 685, 0.058, 0.016);
        } catch { /* O clique continua funcionando sem dispositivo de áudio. */ }
    }

    document.addEventListener("click", event => {
        if (!event.isTrusted) return;
        const button = event.target.closest("button:not(:disabled)");
        if (button) play(button.hasAttribute("data-view") || button.hasAttribute("data-pack"));
    }, true);
    document.addEventListener("change", event => {
        if (!event.isTrusted) return;
        if (event.target === toggle) localStorage.setItem(key, toggle.checked ? "on" : "off");
        if (event.target.matches("select,input[type=checkbox],input[type=radio]")) play(true);
    }, true);
})();

