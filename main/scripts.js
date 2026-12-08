//Session ID generation
let currentPrediction = null;
let nextTopic = null;
let sessionId = localStorage.getItem("sessionId");
const difficultyByDomain = {};

const MIN_DIFFICULTY = 1;
const MAX_DIFFICULTY = 10;
const START_DIFFICULTY = 3;

if(!sessionId) {
	sessionId = crypto.randomUUID();
	localStorage.setItem("sessionId", sessionId);
}

console.log("Session ID: ", sessionId)

//End of Session ID generation


async function loadQuestion() {
	console.log("Requesting Adaptive Q");
	const adaptiveResult = await getAdaptiveQuestion();
// Fetch sends an HTTP requestion to Express. Fetch returns a promise, not 
// the actual question. Await waits for the req to finish.
// In order to use await, need async.
	const question = adaptiveResult.question;
// 	console.log("Question object:", question);
// console.log("Raw difficulty:", question.difficulty);
// console.log("Difficulty type:", typeof question.difficulty);
//Reads JSON from backend and converts to javascript


	currentPrediction = adaptiveResult.prediction;

	document.getElementById("questionContent").textContent =question.questionContent;

	const container = document.getElementById("answers-container");

	container.replaceChildren();
	//empties answers, removes them from screen.

	// This is the answer generation loop.
	question.answers.forEach(function(answer) {
		const button = document.createElement("button");
//Creates an html button through javascript.
		button.className = "individual-answer";
		button.textContent = answer.answerText;
//Sets buttons displayed  content.
		button.addEventListener("click", async function() {
			// Disables answers
			const buttons = container.querySelectorAll(".individual-answer");

			buttons.forEach(function(b) {
				b.disabled = true;
			});

			try {
				const response = await fetch("/api/questions/check",
					{
						method: "POST",
						headers: {
							"Content-Type": "application/json"
						},
						body: JSON.stringify({
							questionId: question.questionId,
							answerId: answer.answerId,
							sessionId: sessionId
						})
					}
				);
				if(!response.ok) {
					throw new Error("Failed to check answer.");
				}
				const currentDifficulty = Number(question.difficulty);
				//note modify sql to fetch difficulty
				const result = await response.json()
				;
				if(result.correct) {
					button.classList.add("correct");
					difficultyByDomain[question.topic] = Math.min(
						MAX_DIFFICULTY,
						currentDifficulty + 1
					);
				} else {
					button.classList.add("incorrect");
					difficultyByDomain[question.topic] = Math.max(
						MIN_DIFFICULTY,
						currentDifficulty - 1
					);
				}
				console.log("Current difficulty:", currentDifficulty);
				console.log("Next target difficulty:", difficultyByDomain[question.topic]
				);
				if(currentPrediction !== null) {
					const probability = currentPrediction.probability;
					const currentDomain = currentPrediction.domain;

					let repeatChance;

					if(!result.correct) {
						repeatChance = 1 - probability;
					} else {
						repeatChance = (1 - probability) * 0.25;
					}

					if(Math.random() < repeatChance) {
						nextTopic = currentDomain;
					} else {
						const otherDomains = domains.filter(
							domain => domain !== currentDomain
						);
						const randomIndex = Math.floor(
							Math.random() * otherDomains.length
						);
						nextTopic = otherDomains[randomIndex];
					}
					    console.log("Predicted correctness:", probability);
    					console.log("Actual correctness:", result.correct);
   						console.log("Repeat chance:", repeatChance);
						console.log("We should do ", nextTopic, " next.");
				}
			} catch(error) {
				console.error("Error checking answer: ", error);

				buttons.forEach(function(b) {
					b.disabled = false;
				});
			}
		});

		container.appendChild(button);
	});
}
const domains = [
    "General Security Concepts",
    "Threats, Vulnerabilities, and Mitigations",
    "Security Architecture",
    "Security Operations",
    "Security Program Management and Oversight"
];

async function getWeakestDomain() {
	const predictions = [];

	for(const domain of domains) {
		const result = await getPrediction(domain);

		predictions.push({
			domain: domain,
			probability: result.probabilityCorrect
		});
	}

	predictions.sort((a, b) => a.probability - b.probability);

	console.log("Weakest Domain predictions: ", predictions);

	return predictions[0];
}

async function getAdaptiveQuestion()  {
	const sessionId = localStorage.getItem("sessionId");

	const selectedDomain = nextTopic ??
	domains[Math.floor(Math.random() * domains.length)];
	const targetDifficulty = difficultyByDomain[selectedDomain] ?? START_DIFFICULTY;

	console.log("Selected next domain:", selectedDomain);
	console.log("Selection reason:", nextTopic ? "ML-guided" : "Random");

	nextTopic = null;
	const params = new URLSearchParams({
		topic: selectedDomain,
		sessionId: sessionId,
		difficulty: targetDifficulty
	});

	const response = await fetch(`/api/questions/next?${params}`);

	if(!response.ok) {
		throw new Error("Failed to retrieve question based on ML.");
	}

	const question = await response.json();
	const result = await getPrediction(question.topic);
	const prediction = {
		domain: question.topic,
		probability: result.probabilityCorrect
	};

	console.log("Domain: ", prediction.domain);
	console.log("Question: ", question);

	return {
		question: question,
		prediction: prediction
	};
}

async function getPrediction(domain) {
	const sessionId = localStorage.getItem("sessionId");

	const params = new URLSearchParams({
		sessionId: sessionId,
		domain: domain
	});
	const response = await fetch(`/api/ml/predict?${params}`);

	if(!response.ok) {
		throw new Error(`ML Prediction failed with HTTP${response.stauts}`);
	}

	const prediction = await response.json();
	console.log("Probability prediction: ",
		prediction.probabilityCorrect
	);
	return prediction;
}
document.getElementById("nextQuestion").addEventListener("click", loadQuestion);
loadQuestion();