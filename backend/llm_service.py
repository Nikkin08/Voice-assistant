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
        messages
    ):
        """
        Generate a response from Qwen using a message history.

        Parameters
        ----------
        messages : list
            List of message dictionaries e.g. [{"role": "user", "content": "..."}]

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

            if not messages:
                return {
                    "success": False,
                    "response": "",
                    "message": "Messages list is empty."
                }

            logger.info("Generating response...")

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
                    max_new_tokens=150,
                    temperature=0.6,
                    top_p=0.9,
                    repetition_penalty=1.1,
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
        messages
    ):
        """
        Basic chat interface using message history.
        """
        return self.generate_response(messages)

    # ======================================================
    # Voice Assistant
    # ======================================================

    def voice_assistant(
        self,
        messages
    ):
        """
        Generate a conversational response using pre-formatted message context.
        """
        return self.generate_response(messages)