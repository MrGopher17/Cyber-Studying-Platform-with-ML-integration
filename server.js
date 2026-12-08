console.log("Running server file:", __filename);
console.log("Process ID:", process.pid);


const express = require("express");
//express is web framework that handles low level HTTP functionality. -->
//Imports the express Library 

const { spawn } = require("node:child_process")
// This is for the prediction.

const Database = require("better-sqlite3");
const path = require("path");
const app = express();
//Creates express application as an app.
app.get("/api/ml/test", (req,res) => {
	console.log("test endpoint");
	res.json({
		message:"Express is fine."
	});
});
// Connects to sqlite bah bah bah
const db = new Database(path.join(__dirname, "questionbase.db"));

// Retrieves files from frontend, register middleware.
// Middleware serves HTML, CSS, and JS files, parses JSON, logs requests
//.static() creaates middleware for static files.
app.use(express.static(path.join(__dirname,"main")));

//Get random question
//api/questions/next is not a directory. URL Path/ API endpoint, 
//though can be renamed.
//(req,res) is request (HTTP) and res is response (in this case, a const question)
// => is a JS way to define a function.
//db.prepare() uses better-sqlite3 to *prepare* js commands. get() retrieves one row.
app.get("/api/questions/next",(req,res) => {
	console.log("Question requested.");
	const { topic, sessionId, difficulty } = req.query;
	const targetDifficulty = Number(difficulty);
	const question = db.prepare(
	`SELECT 
	*
	FROM questions AS q
	WHERE q.topic = ?
		AND NOT EXISTS(
		SELECT 1
		FROM student_responses AS sr
		WHERE sr.questionId = q.questionId
			AND sr.sessionId = ?
			)
	ORDER BY 
		ABS(q.difficulty - ?) ASC,
		RANDOM()
	LIMIT 1`).get(topic, sessionId, difficulty);

console.log("SQLite question:", question);
console.log("SQLite difficulty:", question?.difficulty);
// res is HTTP response, like said previous. Send response status 404.
if(!question) {
	console.log("Error 404. question retrieval was unsuccessful.")
	return res.status(404).json({error: "what the hell goin on"});}


//backticks allow writing strings across multiple lines w/o special characters
// ? tells SQL to expect paramter, which question.questionId supplies. 
// Prevents SQL injection by supplying value from server, not user.
const answers = db.prepare(
`SELECT answerId, answerText
FROM answers
WHERE questionId = ?`).all(question.questionId);


//Sends server data to client.
//Left side is the property name, right side is value from object.
res.json({
questionId: question.questionId,
topic: question.topic,
questionContent: question.questionContent,
difficulty: question.difficulty,
answers: answers
	});
});
app.use(express.json());
app.post("/api/questions/check", (req, res) => {
// http POST request.
	const { questionId, answerId, sessionId} = req.body;
//reads tHREE properties, called object destructuring?
if(typeof sessionId !== "string" || !sessionId)
{
	return res.status(400).json({error: "Session Id is Bitched"});
}

	const answer = db.prepare(
	"SELECT isCorrect FROM answers WHERE questionId = ? AND answerId = ?"
	).get(questionId, answerId);

	if(!answer) {
	return res.status(404).json({error: "there IS no answer"});
	}
	
		const correct = answer.isCorrect === 1;

		//recording of the response
		db.prepare(`
			INSERT INTO student_responses
			(sessionId, questionId, answerId, isCorrect)
			VALUES (?,?,?,?)`).run(
				sessionId,
				questionId,
				answerId,
				Number(correct)
			);
			//run executes sql that post in better-sqlite3
			//number converts boolean to int

			res.json({
				correct:correct
			});
	
});

// Begin prediction
app.get("/api/ml/predict", (req, res) => {
	const { sessionId, domain } = req.query;
	if (!sessionId) {
		return res.status(400).json({
			error: "Missing sessionId."
		})
	}
	if (!domain) {
		return res.status(400).json({
			error: "Missing Domain."
		})
	}

	const python = spawn(
		"/home/rafane73/Downloads/Machine Learning/.venv/bin/python",
		[
			"/home/rafane73/Downloads/Machine Learning/predict.py",
			sessionId,
			domain
		]
	);
	let output = "";
	let errors = "";

	python.stdout.on("data", data => {
		output += data.toString();
	});

	python.stderr.on("data", data => {
		errors += data.toString();
	});

	python.on("error", error => {
		console.error("Python launch error:", error);

		if(!res.headersSent) {
			return res.status(500).json({error: "Python could not be started."});
		}
	});
	
	python.on("close", code => {
		if(res.headersSent) return;
		if(code !== 0)
		{
			console.error("Prediction Error: ", errors);
			return res.status(500).json({
				error: "Predictions fail. Epic!"
			});
		}

		try {
			res.json(JSON.parse(output));
		}
		catch(error) {
			console.error("Python has bad output.", output);

			res.status(500).json({error: "Invalid prediction json girl idfk"});
		}
	});
});

app.listen(3000, () => {
	console.log("Listening to port 3000 :3");
});
//hi guys im a comment in the code

