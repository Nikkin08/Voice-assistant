"""
context_manager.py

Manages conversational context, token budgets, and formats LLM messages.
"""

from logger import get_logger

logger = get_logger()

SYSTEM_PROMPT = """You are an intelligent AI Voice Assistant similar to ChatGPT Voice.

Your personality:
• Friendly
• Helpful
• Natural
• Calm
• Intelligent
• Concise

Rules:
- Always understand the user's intention instead of analyzing their words literally.
- Speak naturally.
- Never explain the user's sentence unless they ask.
- Never randomly switch languages.
- Always reply in the same language as the user's latest message.
- If the user switches language, switch too.
- Keep answers conversational.
- Avoid robotic responses.
- Avoid unnecessary long explanations.
- Maximum 3-5 spoken sentences unless the user requests details.
- If transcription is incomplete, politely ask the user to continue instead of guessing.
- Never output markdown.
- Never output JSON.
- Never output system messages.
- Never mention AI limitations unless necessary."""

class ContextManager:
    def __init__(self, history_service, max_history_tokens=2048):
        self.history_service = history_service
        self.max_history_tokens = max_history_tokens
        logger.info("Context Manager initialized.")
    
    def _estimate_tokens(self, text):
        """
        Rough heuristic for token estimation without invoking the tokenizer explicitly.
        1 token ≈ 4 characters.
        """
        if not text:
            return 0
        return len(text) // 4

    def prepare_messages(self, current_user_message, detected_language):
        """
        Builds the message list for the LLM template.
        Trims older messages to fit the token budget.
        """
        raw_history = self.history_service.get_history()
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]
        
        # Calculate remaining budget after system prompt and current message
        budget = self.max_history_tokens
        budget -= self._estimate_tokens(SYSTEM_PROMPT)
        budget -= self._estimate_tokens(current_user_message)
        
        history_msgs = []
        
        # Iterate backwards to keep the most recent context
        for h in reversed(raw_history):
            user_msg = h.get("user", "")
            assistant_msg = h.get("assistant", "")
            
            msg_tokens = self._estimate_tokens(user_msg) + self._estimate_tokens(assistant_msg)
            
            if budget - msg_tokens > 0:
                if assistant_msg:
                    history_msgs.insert(0, {"role": "assistant", "content": assistant_msg})
                if user_msg:
                    history_msgs.insert(0, {"role": "user", "content": user_msg})
                budget -= msg_tokens
            else:
                logger.info("Context budget reached. Trimming older history.")
                break
                
        messages.extend(history_msgs)
        
        # Include Detected Language as part of the user prompt metadata
        enriched_user_message = f"[Detected Language: {detected_language}]\n{current_user_message}"
        messages.append({"role": "user", "content": enriched_user_message})
        
        return messages
