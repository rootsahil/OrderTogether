import { json } from '@sveltejs/kit';
import Groq from 'groq-sdk';

export async function POST({ request }) {
    const { messages } = await request.json();
    const groq = new Groq({ apiKey: process.env.GROQ_API_KEY });

    try {
        const res = await groq.chat.completions.create({
            messages,
            model: "llama-3.3-70b-versatile",
        });
        return json({ message: res.choices[0].message });
    } catch (e) {
        return json({ error: "Sorry, there was an error." }, { status: 500 });
    }
}