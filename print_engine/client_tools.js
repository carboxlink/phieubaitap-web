function switchExamCode(codeLetter) {
    const codeLabel = (typeof window.examCodeLabel === "string") ? window.examCodeLabel : "MÃ ĐỀ: ";
    document.getElementById("exam-code-label").innerText = codeLabel + codeLetter;
    document.getElementById("ak-code-label").innerText = "MÃ ĐỀ: " + codeLetter;
    const containers = [
        { listId: "mcq-container", akId: "ak-mcq-list" },
        { listId: "fill-container", akId: "ak-fill-list" },
        { listId: "scramble-container", akId: "ak-scramble-list" }
    ];
    containers.forEach(group => {
        const container = document.getElementById(group.listId);
        if (!container) return;
        const items = Array.from(container.children);
        items.sort((a, b) => {
            const idA = parseInt(a.getAttribute("data-orig-id"));
            const idB = parseInt(b.getAttribute("data-orig-id"));
            if (codeLetter === "A") return idA - idB;
            if (codeLetter === "B") return idB - idA;
            return (idA % 2) - (idB % 2) || idA - idB;
        });
        const akAnswers = [];
        items.forEach((item, index) => {
            const numSpan = item.querySelector(".q-num");
            if (numSpan) numSpan.innerText = (index + 1) + ". ";
            container.appendChild(item);
            akAnswers.push((index + 1) + ": " + item.getAttribute("data-ans"));
        });
        const akBox = document.getElementById(group.akId);
        if (akBox) akBox.innerText = akAnswers.join("  |  ");
    });
}
function toggleWordBank(checked) { document.body.classList.toggle("hide-wordbank", !checked); }
function toggleFirstLetterHint(checked) { document.body.classList.toggle("show-first-letter", checked); }
function toggleAnswerKey(checked) { document.body.classList.toggle("hide-answer-key", !checked); }
function toggleEcoPrint(checked) { document.body.classList.toggle("eco-print-mode", checked); }