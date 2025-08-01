import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GrammarCorrector:
    def __init__(self, model_name="prithivida/grammar_error_correcter_v1", device=None):
        """
        Initialize the Grammar Correction model.
        Args:
            model_name: Name or path of the model
            device: Device to run the model on (cpu or cuda)
        """
        self.model_name = model_name
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Using device: {self.device}")
        
        logger.info(f"Loading grammar correction model: {model_name}")
        start_time = time.time()
        
        # For GECToR, we'll use the seq2seq version which is easier to use with HuggingFace
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        self.model.to(self.device)
        self.model.eval()
        
        logger.info(f"Model loaded in {time.time() - start_time:.2f} seconds")

    def correct(self, text):
        """
        Correct grammar errors in the input text.
        Args:
            text: Input text to correct
        Returns:
            Corrected text
        """
        logger.info("Correcting grammar")
        start_time = time.time()
        
        inputs = self.tokenizer(text, return_tensors="pt", padding=True, truncation=True, max_length=512)
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=128,
                num_beams=5,
                early_stopping=True,
                no_repeat_ngram_size=3,
                repetition_penalty=1.5
            )
        
        corrected_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        logger.info(f"Correction completed in {time.time() - start_time:.2f} seconds")
        return corrected_text
    
    def benchmark(self, sentences):
        """
        Benchmark the model on a list of sentences.
        Args:
            sentences: List of sentences to benchmark
        Returns:
            Dictionary with timing and results
        """
        results = []
        total_time = 0
        
        for sentence in sentences:
            start_time = time.time()
            corrected = self.correct(sentence)
            end_time = time.time()
            
            processing_time = end_time - start_time
            total_time += processing_time
            
            results.append({
                "original": sentence,
                "corrected": corrected,
                "time": processing_time
            })
        
        return {
            "results": results,
            "average_time": total_time / len(sentences) if sentences else 0,
            "total_time": total_time
        } 