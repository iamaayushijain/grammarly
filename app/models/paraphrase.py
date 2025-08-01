import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Paraphraser:
    def __init__(self, 
                 short_model_name="humarin/chatgpt_paraphraser_on_T5_base", 
                 long_model_name="facebook/bart-large-cnn", 
                 device=None):
        """
        Initialize the Paraphrasing models.
        Args:
            short_model_name: Model for short text paraphrasing (default: T5)
            long_model_name: Model for long text paraphrasing (default: PEGASUS)
            device: Device to run the model on (cpu or cuda)
        """
        self.short_model_name = short_model_name
        self.long_model_name = long_model_name
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Using device: {self.device}")
        
        # Load short paraphrasing model
        logger.info(f"Loading short paraphrasing model: {short_model_name}")
        start_time = time.time()
        self.short_tokenizer = AutoTokenizer.from_pretrained(short_model_name)
        self.short_model = AutoModelForSeq2SeqLM.from_pretrained(short_model_name)
        self.short_model.to(self.device)
        self.short_model.eval()
        logger.info(f"Short model loaded in {time.time() - start_time:.2f} seconds")
        
        # Load long paraphrasing model
        logger.info(f"Loading long paraphrasing model: {long_model_name}")
        start_time = time.time()
        self.long_tokenizer = AutoTokenizer.from_pretrained(long_model_name)
        self.long_model = AutoModelForSeq2SeqLM.from_pretrained(long_model_name)
        self.long_model.to(self.device)
        self.long_model.eval()
        logger.info(f"Long model loaded in {time.time() - start_time:.2f} seconds")

    def paraphrase(self, text, model_type="short", num_beams=5, num_return_sequences=1, max_length=512):
        """
        Paraphrase the input text.
        Args:
            text: Input text to paraphrase
            model_type: Type of model to use ('short' or 'long')
            num_beams: Number of beams for beam search
            num_return_sequences: Number of paraphrased sequences to return
            max_length: Maximum length of the output sequence
        Returns:
            List of paraphrased texts
        """
        logger.info(f"Paraphrasing with {model_type} model")
        start_time = time.time()
        
        if model_type == "short":
            tokenizer = self.short_tokenizer
            model = self.short_model
            # For T5-like models, we need to prefix the input with "paraphrase: "
            text = f"paraphrase: {text}"
        else:
            tokenizer = self.long_tokenizer
            model = self.long_model
        
        # Ensure text is not empty
        if not text.strip():
            logger.warning("Empty text provided for paraphrasing")
            return [""] * num_return_sequences

        # Ensure beam count >= requested sequences
        num_beams = max(num_beams, num_return_sequences)
        
        # If text is very short, adjust params
        if len(text.split()) < 4:
            logger.info("Very short text detected, adjusting parameters")
            num_beams = max(num_beams, 10)  # More beams for short text
            temperature = 1.0  # Lower temperature for stability
            top_p = 0.9
        else:
            temperature = 1.2  # Higher for more variation
            top_p = 0.95

        # Log the final input text
        logger.info(f"Input text for paraphrasing: {text}")
        
        inputs = tokenizer(text, return_tensors="pt", padding=True, truncation=True, max_length=512)
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        with torch.no_grad():
            # DEBUG: log inputs shapes and values
            logger.debug(f"Input IDs shape: {inputs['input_ids'].shape}")
            if 'attention_mask' in inputs:
                logger.debug(f"Attention mask shape: {inputs['attention_mask'].shape}")
            logger.debug(f"Calling generate() with num_beams={num_beams}, num_return_sequences={num_return_sequences}, max_length={max_length}")
            try:
                outputs = model.generate(
                    **inputs,
                    max_new_tokens=min(max_length, 100),  # Use max_new_tokens instead of max_length
                    num_beams=num_beams,
                    num_return_sequences=num_return_sequences,
                    temperature=temperature,
                    top_p=top_p,
                    repetition_penalty=1.5,
                    do_sample=True,  # Enable sampling for diversity
                    early_stopping=True  # Stop when finished
                )
                # DEBUG: log raw output tensor
                logger.debug(f"Raw generate outputs - shape: {outputs.shape}, values: {outputs}")
            except Exception as e:
                logger.error("Error during model.generate()", exc_info=True)
                # Fallback: return original text(s)
                return [text for _ in range(num_return_sequences)]
        
        # Decode and log each output
        paraphrased_texts = []
        for idx, output in enumerate(outputs):
            try:
                decoded = tokenizer.decode(output, skip_special_tokens=True)
                logger.debug(f"Decoded paraphrase #{idx}: {decoded}")
                
                # Remove any "paraphrase:" prefix that might remain
                if model_type == "short" and decoded.startswith("paraphrase:"):
                    decoded = decoded[len("paraphrase:"):].strip()
            except Exception as e:
                logger.error(f"Error decoding output #{idx}", exc_info=True)
                decoded = ""
            paraphrased_texts.append(decoded)
        
        # Check if we actually got a paraphrase
        unique_outputs = set(paraphrased_texts)
        if len(unique_outputs) == 1 and text.strip().endswith(list(unique_outputs)[0].strip()):
            logger.warning("Model returned original text - trying with higher temperature")
            # Try again with more aggressive settings
            return self.paraphrase(
                text, 
                model_type=model_type, 
                num_beams=num_beams+5,
                num_return_sequences=num_return_sequences,
                max_length=max_length
            )
        
        logger.info(f"Paraphrasing completed in {time.time() - start_time:.2f} seconds")
        return paraphrased_texts
    
    def benchmark(self, sentences, model_type="short"):
        """
        Benchmark the model on a list of sentences.
        Args:
            sentences: List of sentences to benchmark
            model_type: Type of model to benchmark ('short' or 'long')
        Returns:
            Dictionary with timing and results
        """
        results = []
        total_time = 0
        
        for sentence in sentences:
            start_time = time.time()
            paraphrased = self.paraphrase(sentence, model_type=model_type)
            end_time = time.time()
            
            processing_time = end_time - start_time
            total_time += processing_time
            
            results.append({
                "original": sentence,
                "paraphrased": paraphrased,
                "time": processing_time
            })
        
        return {
            "results": results,
            "average_time": total_time / len(sentences) if sentences else 0,
            "total_time": total_time
        } 