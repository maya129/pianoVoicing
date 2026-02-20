/* Piano keyboard visualization and tutorial step navigation. */

(function () {
    "use strict";

    let currentStep = 0;
    const totalSteps = STEPS.length;

    // DOM references
    const btnPrev = document.getElementById("btn-prev");
    const btnNext = document.getElementById("btn-next");
    const stepCounter = document.getElementById("step-counter");
    const chordName = document.getElementById("chord-name");
    const rhNotes = document.getElementById("rh-notes");
    const lhNotes = document.getElementById("lh-notes");
    const canvas = document.getElementById("piano-keyboard");
    const ctx = canvas.getContext("2d");
    const btnSummary = document.getElementById("btn-summary");
    const summaryTable = document.getElementById("summary-table");

    // Piano keyboard layout constants
    // Display from C2 (MIDI 36) to C6 (MIDI 84) = 4 octaves + 1
    const FIRST_MIDI = 36; // C2
    const LAST_MIDI = 84;  // C6

    // White key dimensions
    const WHITE_KEY_W = 18;
    const WHITE_KEY_H = 140;
    const BLACK_KEY_W = 12;
    const BLACK_KEY_H = 90;

    // Which MIDI notes are black keys (within an octave: 1,3,6,8,10)
    const BLACK_OFFSETS = new Set([1, 3, 6, 8, 10]);

    function isBlackKey(midi) {
        return BLACK_OFFSETS.has(midi % 12);
    }

    // Build white key positions
    const whiteKeys = [];
    for (let m = FIRST_MIDI; m <= LAST_MIDI; m++) {
        if (!isBlackKey(m)) {
            whiteKeys.push(m);
        }
    }

    const TOTAL_WIDTH = whiteKeys.length * WHITE_KEY_W;
    canvas.width = TOTAL_WIDTH + 2;
    canvas.height = WHITE_KEY_H + 30; // room for note labels

    // Map white key MIDI → x position
    const whiteKeyX = {};
    whiteKeys.forEach((midi, i) => {
        whiteKeyX[midi] = i * WHITE_KEY_W;
    });

    // Map black key MIDI → x position (between adjacent white keys)
    const blackKeyX = {};
    for (let m = FIRST_MIDI; m <= LAST_MIDI; m++) {
        if (isBlackKey(m)) {
            // Find surrounding white keys
            const prevWhite = m - 1;
            if (prevWhite in whiteKeyX) {
                blackKeyX[m] = whiteKeyX[prevWhite] + WHITE_KEY_W - BLACK_KEY_W / 2;
            }
        }
    }

    // Colors
    const COLOR_RH = "#2980b9";
    const COLOR_RH_COMMON = "#27ae60";
    const COLOR_LH = "#8e44ad";

    function drawKeyboard(rhMidi, lhMidi, commonMidi) {
        const rhSet = new Set(rhMidi);
        const lhSet = new Set(lhMidi);
        const commonSet = new Set(commonMidi);

        ctx.clearRect(0, 0, canvas.width, canvas.height);

        // Draw white keys
        whiteKeys.forEach((midi) => {
            const x = whiteKeyX[midi];
            let fill = "#f5f5f5";
            let labelColor = null;

            if (rhSet.has(midi)) {
                fill = commonSet.has(midi) ? COLOR_RH_COMMON : COLOR_RH;
                labelColor = "#fff";
            } else if (lhSet.has(midi)) {
                fill = COLOR_LH;
                labelColor = "#fff";
            }

            ctx.fillStyle = fill;
            ctx.fillRect(x, 0, WHITE_KEY_W - 1, WHITE_KEY_H);
            ctx.strokeStyle = "#999";
            ctx.strokeRect(x, 0, WHITE_KEY_W - 1, WHITE_KEY_H);

            // Label for C notes
            if (midi % 12 === 0) {
                const octave = Math.floor(midi / 12) - 1;
                ctx.fillStyle = labelColor || "#666";
                ctx.font = "10px sans-serif";
                ctx.textAlign = "center";
                ctx.fillText("C" + octave, x + WHITE_KEY_W / 2, WHITE_KEY_H + 14);
            }
        });

        // Draw black keys on top
        for (let m = FIRST_MIDI; m <= LAST_MIDI; m++) {
            if (!isBlackKey(m)) continue;
            if (!(m in blackKeyX)) continue;

            const x = blackKeyX[m];
            let fill = "#333";
            if (rhSet.has(m)) {
                fill = commonSet.has(m) ? COLOR_RH_COMMON : COLOR_RH;
            } else if (lhSet.has(m)) {
                fill = COLOR_LH;
            }

            ctx.fillStyle = fill;
            ctx.fillRect(x, 0, BLACK_KEY_W, BLACK_KEY_H);
            ctx.strokeStyle = "#222";
            ctx.strokeRect(x, 0, BLACK_KEY_W, BLACK_KEY_H);
        }
    }

    function renderStep(idx) {
        const step = STEPS[idx];

        // Update chord name
        chordName.textContent = step.chord;

        // Update step counter
        stepCounter.textContent = (idx + 1) + " / " + totalSteps;

        // Update button states
        btnPrev.disabled = idx === 0;
        btnNext.disabled = idx === totalSteps - 1;

        // Render RH notes
        rhNotes.innerHTML = "";
        const commonSet = new Set(step.common_tones);
        step.rh_notes.forEach((n) => {
            const tag = document.createElement("span");
            tag.className = "note-tag rh" + (commonSet.has(n.midi) ? " common" : "");
            tag.textContent = n.name;
            rhNotes.appendChild(tag);
        });

        // Render LH notes
        lhNotes.innerHTML = "";
        step.lh_notes.forEach((n) => {
            const tag = document.createElement("span");
            tag.className = "note-tag lh";
            tag.textContent = n.name;
            lhNotes.appendChild(tag);
        });

        // Draw keyboard
        const rhMidi = step.rh_notes.map((n) => n.midi);
        const lhMidi = step.lh_notes.map((n) => n.midi);
        drawKeyboard(rhMidi, lhMidi, step.common_tones);

        // Highlight active row in summary
        const rows = summaryTable.querySelectorAll("tbody tr");
        rows.forEach((row, i) => {
            row.classList.toggle("active", i === idx);
        });
    }

    // Navigation
    btnPrev.addEventListener("click", () => {
        if (currentStep > 0) {
            currentStep--;
            renderStep(currentStep);
        }
    });

    btnNext.addEventListener("click", () => {
        if (currentStep < totalSteps - 1) {
            currentStep++;
            renderStep(currentStep);
        }
    });

    // Keyboard navigation
    document.addEventListener("keydown", (e) => {
        if (e.key === "ArrowLeft" || e.key === "ArrowUp") {
            e.preventDefault();
            btnPrev.click();
        } else if (e.key === "ArrowRight" || e.key === "ArrowDown") {
            e.preventDefault();
            btnNext.click();
        }
    });

    // Summary toggle
    btnSummary.addEventListener("click", () => {
        summaryTable.classList.toggle("hidden");
        btnSummary.textContent = summaryTable.classList.contains("hidden")
            ? "Show Full Progression"
            : "Hide Full Progression";
    });

    // Initial render
    renderStep(0);
})();
