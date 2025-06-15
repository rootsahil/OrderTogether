import { json } from '@sveltejs/kit';
import Groq from 'groq-sdk';

export async function POST({ request }) {
    try {
        // Only read the body once, right here
        const { messages } = await request.json();
        
        if (!process.env.GROQ_API_KEY) {
            console.error('GROQ_API_KEY is not set');
            return json({ error: "API key not configured" }, { status: 500 });
        }
        
        if (!messages || !Array.isArray(messages)) {
            return json({ error: "Invalid messages format" }, { status: 400 });
        }
        
        const groq = new Groq({ apiKey: process.env.GROQ_API_KEY });
        
        const res = await groq.chat.completions.create({
            messages,
            model: "llama-3.3-70b-versatile",
        });
        
        return json({ message: res.choices[0].message });
        
    } catch (error) {
        console.error('API Error:', error);
        return json({ error: "Internal server error" }, { status: 500 });
    }
}
