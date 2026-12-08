console.log("Frontend JS Loading.");
const buttons = 
document.querySelectorAll(".individual-answer");

buttons.forEach(function(button) 
	{
	button.addEventListener("click", function() 
		{
		if(button.dataset.correct === "true") 
			{
			button.classList.add("correct");
			}
		else
			{
			button.classList.add("incorrect");
			}
		buttons.forEach(function(b) 
			{
			b.disabled=true;
		});
		});
});
console.log("Load Question.");
async function loadQuestion() {
	console.log("Requesting Q");
	const response = await fetch("/api/questions/next");
// Fetch sends an HTTP requestion to Express. Fetch returns a promise, not 
// the actual question. Await waits for the req to finish.
// In order to use await, need async.
	const question = await response.json();
//Reads JSON from backend and converts to javascript
	console.log("Q received:", question);

	document.getElementById("question-text").textContent =
		question.questionContent;

	const container = document.getElementById("answers-container");

	container.innerHTML = "";

	question.answers.forEach(function(answer) {
		const button = document.createElement("button");
//Creates an html button through javascript.
		button.className = "individual-answer";
		button.textContent = answer.answerText;
//Sets buttons displayed  content.
		container.appendChild(button);
//Adds button to answers container.
	});
}
console.log(
    "Next Button:",
    document.getElementById("next-question")
);

console.log(
    "Question Text:",
    document.getElementById("question-text")
);

console.log(
    "Answers Container:",
    document.getElementById("answers-container")
);
document.getElementById("next-question").addEventListener("click", loadQuestion);

loadQuestion();
