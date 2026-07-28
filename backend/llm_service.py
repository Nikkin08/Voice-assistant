"""
llm_service.py

Local LLM Service.
"""

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

from logger import get_logger

logger = get_logger()


class LLMService:
    """
    Local LLM Service using Qwen2.5-3B-Instruct.
    """

    def __init__(self):
        try:
            logger.info("Loading Qwen model...")
            self.model_name = "Qwen/Qwen2.5-3B-Instruct"
            
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            
            if self.device == "cuda":
                self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                self.model = AutoModelForCausalLM.from_pretrained(
                    self.model_name,
                    device_map="auto",
                    dtype=torch.float16
                )
            else:
                self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                self.model = AutoModelForCausalLM.from_pretrained(
                    self.model_name,
                    dtype=torch.float32
                )
            
            logger.info("Qwen loaded successfully.")
            
        except Exception as e:
            logger.error(f"Failed to load Qwen model: {e}")
            self.model = None
            self.tokenizer = None

    # ======================================================
    # Generate Response
    # ======================================================

    def generate_response(
        self,
        prompt,
        system_prompt=None
    ):
        """
        Generate a response from Qwen.

        Parameters
        ----------
        prompt : str
            User input.
        system_prompt : str, optional
            Additional system instruction.

        Returns
        -------
        dict
        """

        try:
            if self.model is None or self.tokenizer is None:
                return {
                    "success": False,
                    "response": "",
                    "message": "LLM model is unavailable."
                }

            if not prompt.strip():
                return {
                    "success": False,
                    "response": "",
                    "message": "Prompt is empty."
                }

            logger.info("Generating response...")
            
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            messages.append({"role": "user", "content": prompt})

            text = self.tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True
            )

            inputs = self.tokenizer(
                text,
                return_tensors="pt"
            )

            model_device = next(self.model.parameters()).device
            input_ids = inputs["input_ids"].to(model_device)
            
            attention_mask = None
            if "attention_mask" in inputs:
                attention_mask = inputs["attention_mask"].to(model_device)

            with torch.inference_mode():
                outputs = self.model.generate(
                    input_ids=input_ids,
                    attention_mask=attention_mask,
                    max_new_tokens=512,
                    temperature=0.7,
                    top_p=0.9,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id
                )

            response_ids = outputs[0][input_ids.shape[-1]:]
            answer = self.tokenizer.decode(response_ids, skip_special_tokens=True).strip()

            logger.info("Response generated successfully.")

            return {
                "success": True,
                "response": answer,
                "message": "Success"
            }

        except Exception as e:
            logger.exception("Generation failed.")
            return {
                "success": False,
                "response": "I'm sorry, but I encountered an error while generating a response.",
                "message": str(e)
            }

    # ======================================================
    # Chat
    # ======================================================

    def chat(
        self,
        user_message
    ):
        """
        Basic chat interface.
        """

        return self.generate_response(user_message)

    # ======================================================
    # Voice Assistant
    # ======================================================

    def voice_assistant(
        self,
        user_message
    ):
        """
        Generate a conversational response suitable for speech.
        """

        system_prompt = "You are a helpful multilingual AI Voice Assistant."

        return self.generate_response(
            prompt=user_message,
            system_prompt=system_prompt
        )