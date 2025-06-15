import { json } from '@sveltejs/kit';
import Groq from 'groq-sdk';

export async function POST({ request }) {
    try {
        const { messages } = await request.json();
        
        if (!process.env.GROQ_API_KEY) {
            console.error('GROQ_API_KEY is not set');
            return json({ error: "API key not configured" }, { status: 500 });
        }
        
        if (!messages || !Array.isArray(messages)) {
            return json({ error: "Invalid messages format" }, { status: 400 });
        }
        
        const groq = new Groq({ apiKey: process.env.GROQ_API_KEY });
        
        // Enhanced prompt to encourage better formatting
        const lastMessage = messages[messages.length - 1];
        const enhancedPrompt = `${lastMessage.content}

Please format your response with clear sections and proper spacing:
- Use "## " for main headings (e.g., "## Recipe: [Recipe Name]")
- Use "### " for subheadings (e.g., "### Ingredients:", "### Instructions:")
- Use numbered lists for step-by-step instructions
- Use bullet points for ingredient lists
- Add blank lines between sections for readability
- Include cooking times, temperatures, and serving sizes where relevant
- End with suggestions for leftovers or variations if applicable`;
        
        const enhancedMessages = [
            ...messages.slice(0, -1),
            { ...lastMessage, content: enhancedPrompt }
        ];
        
        const res = await groq.chat.completions.create({
            messages: enhancedMessages,
            model: "llama-3.3-70b-versatile",
            temperature: 0.7,
            max_tokens: 2000,
        });
        
        let content = res.choices[0].message.content;
        
        // Post-process the content to ensure better formatting
        content = formatRecipeContent(content);
        
        return json({ 
            message: {
                role: "assistant",
                content: content
            }
        });
        
    } catch (error) {
        console.error('API Error:', error);
        return json({ error: "Internal server error" }, { status: 500 });
    }
}

function formatRecipeContent(content) {
    // Clean up the content and ensure proper formatting
    let formatted = content
        // Ensure proper spacing around headers
        .replace(/^(#{1,3})\s*(.+)$/gm, '\n$1 $2\n')
        // Ensure numbered lists have proper spacing
        .replace(/^(\d+\.)\s*(.+)$/gm, '\n$1 $2')
        // Ensure bullet points have proper spacing
        .replace(/^([*\-•])\s*(.+)$/gm, '\n$1 $2')
        // Add extra spacing between major sections
        .replace(/\n(##\s)/g, '\n\n$1')
        // Clean up multiple consecutive newlines
        .replace(/\n{3,}/g, '\n\n')
        // Ensure ingredients and instructions sections are properly formatted
        .replace(/(ingredients?:?\s*)/gi, '\n### Ingredients:\n')
        .replace(/(instructions?:?\s*)/gi, '\n### Instructions:\n')
        .replace(/(method:?\s*)/gi, '\n### Method:\n')
        // Format cooking information
        .replace(/(prep time|cooking time|total time|serves?|servings?):?\s*([^\n]+)/gi, '**$1:** $2')
        // Clean up the beginning and end
        .trim();
    
    // If the content doesn't start with a header, add a recipe header
    if (!formatted.match(/^#{1,3}\s/)) {
        formatted = '## Recipe\n\n' + formatted;
    }
    
    return formatted;
}