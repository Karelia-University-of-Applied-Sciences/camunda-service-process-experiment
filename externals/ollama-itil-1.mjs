// index.js
import dotenv from "dotenv";
import { GoogleGenAI } from "@google/genai";
import { Client, logger, Variables } from "camunda-external-task-client-js";

// Camunda configs and connection
const config = { baseUrl: "http://10.31.61.15:8080/engine-rest", use: logger };
const client = new Client(config);


async function askOllamaItil1( prompt ) {
    console.log("Fetch:")
    const res = await fetch("http://10.31.61.132:11434/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        model: "qwen2.5:32b",
        messages: [
            {
                role: "system",
                content:
                "You are an automated ITIL ticket classifier.\n\n"+
                "Allowed outputs (exact match required):\n"+
                "Incident\n"+
                "Service Request\n"+
                "Access Request\n"+
                "Change\n"+
                "Information Request\n"+
                "Security Incident\n\n"+
                "Rules:\n"+
                "- Output exactly one allowed value.\n"+
                "- Never explain your decision."
            },
            {
                role: "user",
                content: "Classify the following message:\n" + prompt
            }],
        stream: false
      }),
    });
  
    if (!res.ok) {
      throw new Error(`Ollama error: ${res.status} ${res.statusText}`);
    }
  
    const data = await res.json();
    return data.message.content;
  }

async function consultGemini( question ) {
  const response = await ai.models.generateContent({
    model: "gemini-2.5-flash",
    contents: question,
  });
  console.log("GEMINI: " + response.text);
  return response.text
}


// test:
console.log("Making a test request first:")
await console.log(askOllamaItil1( "My laptop is extremely slow and keeps crashing" ))


// Camunda worker
client.subscribe("itil-level-1-classifier", async function({ task, taskService }) {
  console.log("worker task: started");
  console.log(JSON.stringify(task))

  // input: topic, message and sender (email)
  const topic = task.variables.get("topic")
  console.log("topic:", topic)

  const message = task.variables.get("message")
  console.log("message:", message)

  const sender = task.variables.get("sender")
  console.log("sender:", sender)

  // find the closes match to the class
  // finally replace any space character with -
  const classification = await askOllamaItil1( message )

  // output: itilCategory (with space chars replaced with -)
  const processVariables = new Variables()
    .set("itilCategory", classification/*.replace(' ', '-')*/)

  console.log("itilCategory: " + classification)

  await taskService.complete( task, processVariables )
  console.log("worker task: finished")
});
