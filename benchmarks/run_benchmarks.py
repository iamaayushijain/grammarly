#!/usr/bin/env python3
"""
Benchmarking script for grammar correction and paraphrasing models.
"""
import os
import sys
import time
import json
import logging
from pathlib import Path

# Add the parent directory to the path to import the app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.models import GrammarCorrector, Paraphraser

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Test sentences with known grammar errors
GRAMMAR_TEST_SENTENCES = [
    "This are a mistake in this sentence.",
    "She dont like to going to the store.",
    "The book were wrote by the famous author.",
    "They was walking to the park yesterday.",
    "The children is playing in the garden.",
    "My brother have three car in his garage.",
    "We goes to the beach every summer.",
    "He don't want to eat vegetables.",
    "She have been working here since 2010.",
    "The students was tired after the exam."
]

# Test sentences for paraphrasing
PARAPHRASE_TEST_SENTENCES = [
    "The quick brown fox jumps over the lazy dog.",
    "I enjoy walking in the park on sunny days.",
    "She decided to pursue a career in medicine after volunteering at a hospital.",
    "The company announced a new product line that will revolutionize the industry.",
    "Despite the challenges, they managed to complete the project ahead of schedule."
]

# Longer paragraphs for long-form paraphrasing
LONG_PARAPHRASE_TEXTS = [
    """Artificial intelligence is transforming industries and changing the way we live and work. 
    From autonomous vehicles to virtual assistants, AI technologies are becoming increasingly integrated into our daily lives. 
    Companies are investing heavily in AI research and development to gain a competitive edge in the market.""",
    
    """Climate change poses significant threats to global ecosystems and human societies. 
    Rising temperatures, extreme weather events, and sea level rise are just a few of the challenges we face. 
    International cooperation and sustainable practices are essential to mitigate these effects and build resilience."""
]

def benchmark_grammar_correction():
    """Benchmark the grammar correction model."""
    logger.info("Starting grammar correction benchmark")
    
    try:
        # Initialize model
        start_time = time.time()
        model = GrammarCorrector()
        model_load_time = time.time() - start_time
        logger.info(f"Model loaded in {model_load_time:.2f} seconds")
        
        # Run benchmark
        results = model.benchmark(GRAMMAR_TEST_SENTENCES)
        
        # Save results
        benchmark_results = {
            "model": model.model_name,
            "model_load_time": model_load_time,
            "average_processing_time": results["average_time"],
            "total_processing_time": results["total_time"],
            "samples": len(results["results"]),
            "results": results["results"]
        }
        
        # Create output directory if it doesn't exist
        os.makedirs("benchmarks/results", exist_ok=True)
        
        # Save to file
        output_path = "benchmarks/results/grammar_benchmark.json"
        with open(output_path, "w") as f:
            json.dump(benchmark_results, f, indent=2)
        
        logger.info(f"Grammar correction benchmark results saved to {output_path}")
        
        return benchmark_results
        
    except Exception as e:
        logger.error(f"Error in grammar correction benchmark: {e}")
        return None

def benchmark_paraphrasing():
    """Benchmark the paraphrasing models."""
    logger.info("Starting paraphrasing benchmark")
    
    try:
        # Initialize model
        start_time = time.time()
        model = Paraphraser()
        model_load_time = time.time() - start_time
        logger.info(f"Models loaded in {model_load_time:.2f} seconds")
        
        # Run short paraphrasing benchmark
        short_results = model.benchmark(PARAPHRASE_TEST_SENTENCES, model_type="short")
        
        # Run long paraphrasing benchmark
        long_results = model.benchmark(LONG_PARAPHRASE_TEXTS, model_type="long")
        
        # Save results
        benchmark_results = {
            "short_paraphrase": {
                "model": model.short_model_name,
                "model_load_time": model_load_time / 2,  # Approximate time for just the short model
                "average_processing_time": short_results["average_time"],
                "total_processing_time": short_results["total_time"],
                "samples": len(short_results["results"]),
                "results": short_results["results"]
            },
            "long_paraphrase": {
                "model": model.long_model_name,
                "model_load_time": model_load_time / 2,  # Approximate time for just the long model
                "average_processing_time": long_results["average_time"],
                "total_processing_time": long_results["total_time"],
                "samples": len(long_results["results"]),
                "results": long_results["results"]
            }
        }
        
        # Create output directory if it doesn't exist
        os.makedirs("benchmarks/results", exist_ok=True)
        
        # Save to file
        output_path = "benchmarks/results/paraphrase_benchmark.json"
        with open(output_path, "w") as f:
            json.dump(benchmark_results, f, indent=2)
        
        logger.info(f"Paraphrasing benchmark results saved to {output_path}")
        
        return benchmark_results
        
    except Exception as e:
        logger.error(f"Error in paraphrasing benchmark: {e}")
        return None

def main():
    """Run all benchmarks."""
    logger.info("Starting benchmarks")
    
    # Run grammar correction benchmark
    grammar_results = benchmark_grammar_correction()
    
    # Run paraphrasing benchmark
    paraphrase_results = benchmark_paraphrasing()
    
    # Print summary
    if grammar_results:
        logger.info(f"Grammar correction - Avg. time: {grammar_results['average_processing_time']:.2f}s")
    
    if paraphrase_results:
        logger.info(f"Short paraphrasing - Avg. time: {paraphrase_results['short_paraphrase']['average_processing_time']:.2f}s")
        logger.info(f"Long paraphrasing - Avg. time: {paraphrase_results['long_paraphrase']['average_processing_time']:.2f}s")
    
    logger.info("Benchmarks completed")

if __name__ == "__main__":
    main() 